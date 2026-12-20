# Что такое юнит

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для архитектуры и полей; значения и полный список параметров — [`../definitions/unitdefs/reference.md`](../definitions/unitdefs/reference.md).

Страница объясняет, чем отличается описание типа юнита (`UnitDef`) от конкретного юнита на карте (`CUnit`), как связаны `unitDefID` и `UnitID` и из каких частей состоит экземпляр. Она нужна, когда вы пишете Lua-гаджеты, работающие с выжившими/созданными юнитами, или читаете C++-код симуляции.

## Два уровня: `UnitDef` и `CUnit`

| Сущность | Где хранится | Назначение |
|---|---|---|
| `UnitDef` | `unitDefsVector` в `CUnitDefHandler`, доступ по `id` и имени | Неизменяемое описание типа: здоровье, стоимость, оружие, `MoveDef`, флаги способностей, модель, скрипт, `armorType`, `category`, `customParams` |
| `CUnit` | пул `unitMemPool`, массив `unitHandler.units[id]` | Конкретный юнит на карте: позиция, скорость, текущее здоровье, команды, скрипт, оружие, транспортируемые юниты, группы, ресурсы |

`CUnit` наследуется от `CSolidObject` → `CWorldObject` (`rts/Sim/Units/Unit.h`: [`Unit.h#L65`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L65)). `UnitDef` наследуется от `SolidObjectDef` (`rts/Sim/Units/UnitDef.h`: [`UnitDef.h#L61`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L61)).

Идентификатор типа (`unitDefID`) и идентификатор экземпляра (`UnitID`) — разные числа:

- `unitDef->id` — индекс в `unitDefsVector`; `UnitDefs[unitDefID]` в Lua возвращает прокси-таблицу этого `UnitDef`.
- `unit->id` — слот в `CUnitHandler::units` (0…`maxUnits-1`). ID переиспользуются после удаления через `SimObjectIDPool`; поэтому нельзя хранить «сырой» ID бесконечно, а `unit->GetTransporter()`/зависимости используют объектные связи. В Lua ID освобождается с задержкой после смерти (`CUnitHandler::DeleteUnit`, [`UnitHandler.cpp#L277`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L277)); `Spring.DestroyUnit(..., cleanupImmediately=true)` ускоряет переиспользование ID.
- Лимит: `MAX_UNITS = 32000`, `MAX_FEATURES = 32000` (`rts/Sim/Misc/GlobalConstants.h`, [`GlobalConstants.h#L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114)). Глобальный `maxUnits` вычисляется как сумма лимитов команд (`CUnitHandler::Init`, [`UnitHandler.cpp#L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L113)); `UnitDef::maxThisUnit` ограничивает число юнитов типа на команду.

## Практический пример: определение и экземпляр

```lua
-- Synced-гаджет: читает определение и меняет здоровье конкретного экземпляра.
function gadget:UnitCreated(unitID, unitDefID, teamID, builderID)
    local def = UnitDefs[unitDefID]          -- описание типа (UnitDef)
    Spring.Echo("created", def.name, "humanName:", def.humanName)

    -- health у экземпляра (CUnit), а не у UnitDef:
    local health, maxHealth = Spring.GetUnitHealth(unitID)
    Spring.Echo("unit", unitID, "HP", health, "/", maxHealth)
end
```

`UnitDefs[unitDefID]` — read-only описание (кроме режима `editDefs`): изменение `UnitDefs[id].health` затронуло бы все будущие и, при пересчёте, текущие экземпляры, а `Spring.SetUnitMaxHealth(unitID, value)` меняет только один конкретный юнит. Всегда проверяйте, что `unitID` ещё жив: ID может быть переиспользован после `Spring.DestroyUnit`/`UnitDestroyed`.

```lua
local ud = UnitDefs[Spring.GetUnitDefID(unitID)]
if ud and ud.isBuilding then
    Spring.Echo("this unit is a building")
end
```

## Состав экземпляра `CUnit`

Имя типа, модель, оружие и способности берутся из `UnitDef` и копируются/связываются в `CUnit::PreInit`/`PostInit` ([`Unit.cpp#L202`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L202), [`Unit.cpp#L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L335)):

??? note "Внутреннее устройство движка (C++): поля CUnit"
    - `unitDef` — указатель на определение; `featureDefID` — индекс будущего обломка (из `UnitDef::wreckName`, если он найден).
    - `moveType` (`AMoveType*`) — выбранный `MoveTypeFactory`; `moveDef` — `MoveDef` для наземных юнитов; для воздуха/статики `moveDef == nullptr`.
    - `commandAI` (`CCommandAI*`) — выбранный `CUnitLoader::NewCommandAI`: `CFactoryCAI`, `CBuilderCAI`, `CAirCAI`, `CMobileCAI` или базовый `CCommandAI`.
    - `script` (`CUnitScript*`) — COB-инстанс, Lua-инстанс или `CNullUnitScript` (см. [анимации](../animations/index.md)).
    - `weapons` — вектор `CWeapon*`, создаётся в `PostInit` из `unitDef->weapons` (`CWeaponLoader::LoadWeapons`, [`WeaponLoader.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L52)).
    - `localModel` — копия/ссылки на модель `model`, список `LocalModelPiece`; используется скриптом и рендером.
    - `team`, `allyteam`, `paletteIndex`, `heading`, `buildFacing`, `xsize`/`zsize` (с учётом поворота `buildFacing`), `mass`, `health`/`maxHealth`, `cost`/`buildTime`, `armorType`, `category`.
    - Ресурсные поля: `storage`, `harvestStorage`, `resourcesMake/Use`, `metalExtract` (для экстракторов), `upkeep`/`makesResources`.
    - Сенсоры: `losRadius`/`airLosRadius` (в `PreInit` — `real*`, а текущие `losRadius`/`airLosRadius` включают непостроенное состояние), `radarRadius`, `sonarRadius`, `jammerRadius`, `sonarJamRadius`, `seismicRadius`, `seismicSignature`, `stealth`, `sonarStealth`.
    - Транспорт: `transportedUnits`, `transporter`, `transportCapacityUsed`, `transportMassUsed`, `loadingTransportId`, `unloadingTransportId`.
    - Группы и выделение: `isSelected`, `noSelect`, `noGroup`, `uiGroupHandlers[team]` (см. [groups-and-selection.md](groups-and-selection.md)).
    - Прочее: `activated`, `beingBuilt`, `buildProgress`, `paralyzeDamage`, `captureProgress`, `experience`/`limExperience`, `delayedWreckLevel`, `deathScriptFinished`, `isDead`, `stunned`, `isCloaked`, `wantCloak`, `useHighTrajectory`.

## Специализированные C++-подклассы

`CUnitHandler::NewUnit(const UnitDef*)` ([`UnitHandler.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L73)) выбирает подкласс по предикатам `UnitDef`:

| Условие (`UnitDef::...`) | Класс |
|---|---|
| `IsFactoryUnit()` (`isFactory`) | `CFactory` |
| `IsMobileBuilderUnit() \|\| IsStaticBuilderUnit()` (`builder && buildSpeed>0 && buildDistance>0`) | `CBuilder` |
| `IsBuildingUnit() && IsExtractorUnit()` (`extractsMetal>0 && extractRange>0`) | `CExtractorBuilding` |
| иначе | `CUnit` |

Предикаты определены в `rts/Sim/Units/UnitDef.h#L66-L89` ([`UnitDef.h#L66`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L66)). Обратите внимание: фабрика должна быть и строителем, и зданием (`isFactory` проверяется в `UnitDef.cpp#L717`); если `isFactory=true` без `builder`/`yardMap`, движок сбрасывает флаг с предупреждением.

## Откуда берутся определения

`gamedata/defs.lua` последовательно загружает `unitDefs`, `featureDefs`, `weaponDefs`, `armorDefs`, `moveDefs` и `defs_post` ([`defs.lua#L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L39)). Для `UnitDefs`:

1. Выполняется `gamedata/unitdefs_pre.lua` (если есть).
2. Читаются `units/*.fbi` через TDF-парсер (`parse_fbi.lua`).
3. Читаются `units/*.lua` — они перекрывают FBI-записи с тем же именем.
4. Выполняется `gamedata/unitdefs_post.lua`.
5. `CUnitDefHandler::Init` обрабатывает таблицу `UnitDefs`, затем `CleanBuildOptions()` и `ProcessDecoys()` ([`UnitDefHandler.cpp#L31`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L31)).

> В исходниках `2026.11.11` файлов `gamedata/unitdefs/*.lua` как места хранения определений нет: загрузчик читает `units/`. `gamedata/unitdefs.lua` — это сборочный скрипт, а не сами определения ([`unitdefs.lua#L51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L51)). Подробнее — [definitions/unitdefs/index.md](../definitions/unitdefs/index.md).

## Lua-представление

В Lua доступны глобальные таблицы `UnitDefs` (по `unitDefID`), `UnitDefNames` (по имени), а также `Spring.GetUnitDefID`, `Spring.GetUnitDefDimensions` (`LuaUnitDefs.cpp`, `LuaSyncedRead.cpp`). Прокси-таблица `UnitDefs[id]` отдаёт поля из `InitParamMap()` ([`LuaUnitDefs.cpp#L558`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L558)); функции-геттеры (`buildOptions`, `weapons`, `customParams`, `model`, `moveDef`, `sounds`, `modCategories`, `springCategories`, `noChaseCategories`) возвращают вложенные таблицы. Часть имён в Lua — legacy-алиасы (`canSelfD`, `sightDistance`/`losRadius`, `sightEmitHeight`/`losHeight`, `cruiseAltitude`/`wantedHeight`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `attempt to index a nil value` при `UnitDefs[defID]` | Неверный `unitDefID` или определение было удалено загрузчиком | Проверьте `Spring.GetUnitDefID(unitID)` и лог загрузки (например, missing model) |
| Команда/скрипт работает не с тем юнитом | Сохранён старый `UnitID` после смерти, слот переиспользован | Подпишитесь на `UnitDestroyed` и удаляйте ID из своих таблиц; проверяйте `Spring.ValidUnitID(unitID)` |
| Изменение `UnitDefs[id].health` не меняет уже существующих юнитов | Экземпляр хранит собственные `health`/`maxHealth` | Для конкретного экземпляра используйте `Spring.SetUnitMaxHealth`/`Spring.SetUnitHealth` |
| Попытка записать поле `UnitDefs[id]` выбрасывает ошибку | Режим `editDefs` выключен или поле — getter | Меняйте параметры во входном файле; для рантайма используйте `editDefs` только в разработке |

## Связанные материалы

- [Жизненный цикл](lifecycle.md) · [Характеристики и броня](stats-armor-categories.md) · [Движение](movement-basics.md)
- [UnitDef: определение](../definitions/unitdefs/index.md) · [MoveDef](../definitions/movedefs/index.md)
- [Юниты: индекс раздела](index.md) · [Примеры для юнитов](examples.md)

## Следующий шаг

Изучите [жизненный цикл юнита](lifecycle.md): как экземпляр создаётся, строится и удаляется.
