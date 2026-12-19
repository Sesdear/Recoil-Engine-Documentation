# БТР и транспорт

**Статус:** `VERIFIED_SOURCE` (`Unit.cpp#L2586-L2795`, `MobileCAI.cpp`, `UnitDef.cpp#L538-L556`). Полное описание механики — в [transports.md](transports.md); здесь — как собрать транспортный `UnitDef`.

## Что делает юнит транспортом

- `transportCapacity > 0` и `transportMass > 0`. Вместимость считается в клетках футпринта: `transportCapacityUsed += unit->xsize / SPRING_FOOTPRINT_SCALE` (то есть `footprintX` перевозимого). `transportMass` — максимальная суммарная масса пассажиров; `minTransportMass` (по умолчанию 0) — минимальная масса пассажира.
- `transportSize`/`minTransportSize` ограничивают `xsize` пассажира: условие `xsize <= transportSize*2` и `xsize >= minTransportSize*2` (с учётом того, что `xsize = footprint*2`). Практически `transportSize` — максимальная ширина футпринта в клетках.
- `loadingRadius` (по умолчанию 220) — радиус, в пределах которого транспорт может загружать/выгружать юнитов (`ExecuteLoadUnits`, `ExecuteUnloadUnit` требуют `SqDistance2D(pos) < (loadingRadius*0.9)^2` при выгрузке).
- `transportUnloadMethod`: `0` — `land` (выгрузка на землю), `1` — `drop` (сброс с воздуха, только если транспорт умеет летать), `2` — `landflood` (заполнение ближайших свободных мест). См. `MobileCAI.cpp#L1524-L1548`.
- `cantBeTransported` по умолчанию `!RequireMoveDef()` (неподвижные здания нельзя перевозить); у мобильных обычно `false`.

## Особенности APC

| Поле | Эффект для БТР |
|---|---|
| `canMove`, `speed`, `movementClass` | Обычно наземный `Tank`/`Hover` `MoveDef`; `CUnitLoader::NewCommandAI` даёт `CMobileCAI` (или `CBuilderCAI`, если `builder=true`) |
| `isFirePlatform` | `true` — перевозимые не оглушаются и могут стрелять; оружие перевозимых обновляется, пока они внутри (`AttachUnit` ставит `SetStunned(!isFirePlatform && IsTransportUnit())`). Однако цельность/позиция пассажира всё равно задаётся `UpdateTransportees` |
| `holdSteady` | `true` — пассажир привязывается к матрице piece (а не к корпусу), сохраняя собственную ориентацию относительно `QueryTransport(passengerID)` |
| `releaseHeld` | `false` (по умолчанию у `UnitDef` — `false`! см. `UnitDef.cpp#L551`) — при гибели транспорта пассажиры получают `DoDamage(1e6)` и погибают; `true` — выгружаются/разлетаются |
| `transportByEnemy` | `false` запрещает захват врагов в плен; по умолчанию `true` |
| `fallSpeed`/`unitFallSpeed` | Скорость падения при `Drop`: `fallSpeed = mix(unitDef->unitFallSpeed, parent->unitDef->fallSpeed, unitDef->unitFallSpeed <= 0)`, где `parent` — транспорт (`Unit.cpp#L643`). У `UnitDef` оба по умолчанию: `fallSpeed=0.2`, `unitFallSpeed=0` |
| `unloadSpread` | Разброс точек выгрузки `landflood`/`drop` (умножается на радиус пассажира, минимум 1) |
| `isFirePlatform` + оружие APC | APC может иметь собственное оружие (`weapons`), как обычный юнит; `CUnitLoader::NewCommandAI` для `IsTransportUnit()` без `canfly` даёт `CMobileCAI` (см. `UnitLoader.cpp#L44`) |

## Взаимодействие с пассажирами

- **Посадка:** `CMD_LOAD_UNITS` (на цель) или `CMD_LOAD_ONTO` (перевозимый юнит -> транспорт). Для воздушных транспортов (`CHoverAirMoveType`) `MobileCAI` ждёт совпадения позиции/угла/вертикали (`AIRTRANSPORT_DOCKING_RADIUS=16`, `AIRTRANSPORT_DOCKING_ANGLE=50°`), вызывает `script->BeginTransport(unit)`, затем `AttachUnit(unit, script->QueryTransport(unit))`.
  Наземный транспорт использует `script->TransportPickup(unit)` (скриптовая анимация перед погрузкой). Скриптовые callin'ы: `QueryTransport(passengerID)` должен вернуть **piece index**; в Lua-скриптах возвращайте результат `piece("cargo")` (1-based; `CLuaUnitScript::RunQueryCallIn` вычитает 1 перед возвратом в C++), см. [animations/events-callins.md](../animations/events-callins.md).
- **Выгрузка:** `CMD_UNLOAD_UNIT` (один юнит) или `CMD_UNLOAD_UNITS` (область/точка, радиус). Для `CHoverAirMoveType` выгрузка происходит через `DetachUnit` + `SetGoal` (юнит остаётся висеть/отходит); для `UNLOAD_DROP` — `DetachUnitFromAir` → `Drop` → `CMD_MOVE` после приземления. `script->TransportDrop(passengerID, x,y,z)` вызывается для каждого выгружаемого; `script->EndTransport()` — когда список опустел.
- **Оглушение:** вне `isFirePlatform` пассажир оглушён (`SetStunned(true)` при `AttachUnit`). Он не получает приказов, но его `health`/`paralyzeDamage` могут меняться; при `DetachUnitCore` оглушение пересчитывается по `paralyzeDamage`.
- **Смерть транспорта:** `ReleaseTransportees` (см. [transports.md](transports.md)): при `releaseHeld=false` убивает пассажиров; при `true` — пытается разместить их в свободных точках (для наземных) или бросает (`Drop`). `transportByEnemy` и `AllowUnitTransport`/`AllowUnitTransportLoad/Unload` — точки контроля для гаджетов.
- **Погрузка врагов:** `transportByEnemy=false` запрещает перевозить врагов; союзные/свои всегда разрешены (проверка `teamHandler.AlliedTeams(unit->team, team)`). Замаскированных врагов перевозить нельзя.
- **Ограничения массы:** `unit->mass >= CSolidObject::DEFAULT_MASS` запрещает перевозить «неинициализированный» юнит; `unit->beingBuilt` — запрещено; сумма `unit->mass + transportMassUsed > transportMass` — запрещено.
- **Ресурсы/зависимости:** `UnitLoaded`/`UnitUnloaded` отправляются из `AttachUnit`/`DetachUnitCore`; при `ChangeTeam` транспорта его пассажиры не меняют команду автоматически (остаются в `transportedUnits`); при смерти/удалении транспорта вызывается `ReleaseTransportees`.

## `UnitDef`-поля (сводка)

```lua
-- units/apc.lua (иллюстративно, не запускалось)
local unitDef = {
    name          = "apc",
    objectName    = "apc.s3o",
    movementClass = "Tank2",
    canMove       = true,
    speed         = 42,
    maxAcc        = 0.1,
    maxDec        = 0.12,
    turnRate      = 900,
    footprintX    = 2,
    footprintZ    = 2,
    health        = 900,
    metalCost     = 220,
    buildTime     = 14,

    transportCapacity     = 4,     -- 4 клетки футпринта пассажиров
    transportSize         = 2,     -- пассажир не шире 2 клеток
    minTransportSize      = 1,
    transportMass         = 600,
    minTransportMass      = 0,
    loadingRadius         = 140,
    unloadSpread          = 5,
    transportUnloadMethod = 0,     -- land
    isFirePlatform        = false, -- пассажиры оглушены
    holdSteady            = false,
    releaseHeld           = true,  -- пассажиры выживают при гибели APC
    transportByEnemy      = false,
    fallSpeed             = 0.2,
    unitFallSpeed         = 0,     -- 0 => использовать fallSpeed транспорта

    weapons = {
        [1] = { name = "apc_mg", maxAngleDif = 180 },
    },
    customParams = { role = "apc" },
}
return { apc = unitDef }
```

```lua
-- weapons/apc_mg.lua (иллюстративно; отдельный файл)
return {
    apc_mg = {
        name       = "APC Machine Gun",
        weaponType = "Rifle",
        turret     = true,        -- тег WeaponDef
        range      = 220,
        reloadTime = 0.6,
        damage     = { default = 22, light = 28 },
    },
}
```

## Ссылки

- [`rts/Sim/Units/Unit.cpp#L2586` — CanTransport/AttachUnit/DetachUnit](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2586)
- [`rts/Sim/Units/CommandAI/MobileCAI.cpp#L1400` — ExecuteLoadUnits/Unload](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1400)
- [`rts/Sim/Units/UnitDef.cpp#L538-L556` — поля транспорта](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L538)
- [transports.md](transports.md) — полная механика и API.
