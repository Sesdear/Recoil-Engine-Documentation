# Юниты и объекты мира

Страница описывает C++-модель объектов Recoil Engine: иерархию `CObject`/`CWorldObject`/`CSolidObject`/`CUnit`/`CFeature`/`CProjectile`/`CWeapon`, загрузку определений, пулы памяти и лимиты, жизненный цикл юнитов/фич/снарядов и ECS-реестр. Она нужна C++-разработчику, который меняет объекты мира, лимиты/пулы или загрузчики.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Геймплейные детали — в [../units/index.md](../units/index.md), [../weapons/index.md](../weapons/index.md), [../projectiles/index.md](../projectiles/index.md).

## 1. Иерархия объектов

```mermaid
classDiagram
  CObject <|-- CWorldObject
  CWorldObject <|-- CSolidObject
  CSolidObject <|-- CUnit
  CSolidObject <|-- CFeature
  CWorldObject <|-- CExpGenSpawnable
  CExpGenSpawnable <|-- CProjectile
  CProjectile <|-- CWeaponProjectile
  CWeaponProjectile <|-- CBeamLaserProjectile
  CWeaponProjectile <|-- CEmgProjectile
  CWeaponProjectile <|-- CExplosiveProjectile
  CWeaponProjectile <|-- CFireBallProjectile
  CWeaponProjectile <|-- CFlameProjectile
  CWeaponProjectile <|-- CLargeBeamLaserProjectile
  CWeaponProjectile <|-- CLaserProjectile
  CWeaponProjectile <|-- CLightningProjectile
  CWeaponProjectile <|-- CMissileProjectile
  CWeaponProjectile <|-- CStarburstProjectile
  CWeaponProjectile <|-- CTorpedoProjectile
  CObject <|-- CWeapon
  CObject <|-- AMoveType
  AMoveType <|-- CGroundMoveType
  AMoveType <|-- CStaticMoveType
  AMoveType <|-- CScriptMoveType
  AMoveType <|-- AAirMoveType
  AAirMoveType <|-- CHoverAirMoveType
  AAirMoveType <|-- CStrafeAirMoveType
  CUnit <|-- CBuilder
  CUnit <|-- CFactory
  CUnit <|-- CExtractorBuilding
```

- `CObject` — базовый объект с зависимостями (`DependentDied`), `CWorldObject` добавляет позицию/скорость/радиус и
  draw-флаги (`GetDrawPos(t)` для интерполяции) ([WorldObject.h:25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L25) — `VERIFIED_SOURCE`).
- `CSolidObject` — физический объект с массой, коллизией, `blockingMap`, `physicalState`, `losStatus`, `team`,
  `allyteam`, `unitDef`/`yardmap` и т.п.; `CUnit` и `CFeature` наследуют его
  ([SolidObject.h:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L56), [Unit.h:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L65), [Feature.h:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.h#L23)).
- `CExpGenSpawnable` — базовый для снарядов/эффектов, поддерживает динамическое создание по строковому типу
  (`spawnables`), `CProjectile` — базовый снаряд с `synced`-флагом, владельцем, временем жизни, коллизиями
  ([ExpGenSpawnable.h:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExpGenSpawnable.h#L17), [Projectile.h:26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.h#L26)).
- `CWeapon : CObject` — оружие юнита; подклассы: `CBeamLaser`, `CBombDropper`, `CCannon`, `CDGunWeapon`,
  `CEmgCannon`, `CFlameThrower`, `CLaserCannon`, `CLightningCannon`, `CMeleeWeapon`, `CMissileLauncher`,
  `CNoWeapon`, `CPlasmaRepulser`, `CRifle`, `CStarburstLauncher`, `CTorpedoLauncher`
  (`rts/Sim/Weapons/*.h`, [Weapon.h:27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.h#L27) — `VERIFIED_SOURCE`).
- `AMoveType : CObject` — стратегии движения; `MoveTypeFactory::GetMoveType()` создаёт `CGroundMoveType` для
  наземных, `CStrafeAirMoveType`/`CHoverAirMoveType` для воздушных, `CStaticMoveType` для неподвижных;
  `CScriptMoveType` — при включении script move type ([MoveTypeFactory.cpp:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23) — `VERIFIED_SOURCE`).

## 2. Определения (`*Def`)

- `UnitDef : SolidObjectDef` (`rts/Sim/Units/UnitDef.h`), `FeatureDef` (`rts/Sim/Features/FeatureDef.h`),
  `WeaponDef` (`rts/Sim/Weapons/WeaponDef.h`), `MoveDef` (`rts/Sim/MoveTypes/MoveDef.h`).
- Загрузка: `gamedata/defs.lua` парсится `CGame::LoadDefs`; `CUnitDefHandler::Init`, `CWeaponDefHandler::Init`,
  `CFeatureDefHandler::Init`, `MoveDefHandler::Init` заполняют векторы определений; поля читаются через `DEFTAG`/
  `WEAPONTAG` (см. [../engine-development/adding-definition-tag.md](../engine-development/adding-definition-tag.md))
  ([UnitDefHandler.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.h#L16), [Game.cpp:573](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L573) — `VERIFIED_SOURCE`).
- `UnitDef` содержит флаги типов (`IsGroundUnit`, `IsAirUnit`, `IsBuilderUnit`, `IsFactoryUnit`, ...), параметры
  движения/ресурсов/LOS/оружие/модель; `CUnitDefHandler` хранит `unitDefsVector` (ID 0 зарезервирован, валидные
  ID > 0), карту имён `unitDefIDs`, decoy-карты ([UnitDef.h:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L71), [UnitDefHandler.h:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.h#L30) — `VERIFIED_SOURCE`).
- Lua-представление определений (`UnitDefs`, `WeaponDefs`, `FeatureDefs`) — прокси-таблицы через `ParamMap`/
  `DataElement` (`LuaUnitDefs.cpp`, `LuaWeaponDefs.cpp`, `LuaFeatureDefs.cpp`, `LuaDefs.h`), с поддержкой
  `deprecated`-полей и записи только при `gs->editDefsEnabled`.

## 3. Хранилища и лимиты

| Сущность | Лимит | Пул | ID-пространство | Источник |
|---|---:|---|---|---|
| Юниты | `MAX_UNITS = 32000` | `UnitMemPool`: на x86_64 `StaticMemPoolT<MAX_UNITS, LargestDerivedFromCUnit>` (union `CBuilder`/`CFactory`/`CExtractorBuilding`), иначе `FixedDynMemPoolT<MAX_UNITS/1000, MAX_UNITS/32, ...>` | `SimObjectIDPool` в `CUnitHandler` (0..MAX_UNITS, `AssignID`/`RecycleID`) | [GlobalConstants.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114), [UnitMemPool.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitMemPool.h#L13) |
| Фичи | `MAX_FEATURES = 32000` | `FeatureMemPool`: `StaticMemPoolT<MAX_FEATURES, CFeature>` или `FixedDynMemPoolT<...>` | `idPool` в `CFeatureHandler` | [GlobalConstants.h:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L115), [FeatureMemPool.h:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureMemPool.h#L9) |
| Снаряды | `MAX_PROJECTILES = 128000` | `ProjMemPool`: `StaticMemPool<MAX_PROJECTILES, AlignUp(sizeof(CStarburstProjectile),16), 16>` или `FixedDynMemPool` | `ProjectileHandler` (контейнеры synced/unsynced + ID) | [GlobalConstants.h:116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L116), [ProjectileMemPool.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileMemPool.h#L10) |
| Оружие | `MAX_UNITS * MAX_WEAPONS_PER_UNIT` (`32`) | `WeaponMemPool`: `StaticMemPool<MAX_UNITS*MAX_WEAPONS_PER_UNIT, AlignUp(sizeof(CPlasmaRepulser),8), 8>` (комментарий: ~742 МБ на x86_64) | — | [GlobalConstants.h:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L126), [WeaponMemPool.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponMemPool.h#L11) |

- `MAX_UNITS + MAX_FEATURES < 65536` — `static_assert` в `GlobalConstants.h` из-за упаковки ID юнитов/фич в 16 бит
  сетевого протокола ([GlobalConstants.h:118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L118) — `VERIFIED_SOURCE`).
- `CUnitHandler::Init()` вычисляет `maxUnits = CalcMaxUnits()` как сумму `GetMaxUnits()` активных команд (с
  учётом Gaia), резервирует `units.resize(maxUnits, nullptr)`, `idPool.Expand(0, MAX_UNITS)`, `unitMemPool.reserve(128)`
  ([UnitHandler.cpp:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L86) — `VERIFIED_SOURCE`).
- `CUnitHandler::NewUnit(ud)` выбирает конкретный класс по `UnitDef` и размещает его в пуле (`CFactory`,
  `CBuilder`, `CExtractorBuilding`, `CUnit`) ([UnitHandler.cpp:61](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L61) — `VERIFIED_SOURCE`).
- `CUnit` дополнительно хранит inline-буферы для размещения `CCommandAI`, `AMoveType`, `CUnitScript` внутри объекта
  (без отдельных аллокаций): `usMemBuffer[sizeof(CLuaUnitScript)]`, `amtMemBuffer[sizeof(CGroundMoveType)]`,
  `smtMemBuffer[sizeof(CScriptMoveType)]`, `caiMemBuffer[sizeof(CBuilderCAI)]` ([Unit.h:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L306) — `VERIFIED_SOURCE`).

## 4. Жизненный цикл и загрузчики

### 4.1 Юниты

- `CUnitLoader::LoadUnit(params)`:
  1. проверяет `unitHandler.CanAddUnit(params.unitID)` (ID свободен/из пула; `params.unitID < 0` — случайный из пула);
  2. при `teamID < 0` использует Gaia-команду (если есть);
  3. `unit = CUnitHandler::NewUnit(ud)` — placement new из `unitMemPool`;
  4. `unit->entityReference = Sim::registry.create()` — создаёт ECS-сущность (`entt::registry`);
  5. `unit->PreInit(params)`, `unit->PostInit(params.builder)`;
  6. при `flattenGround` — `FlattenGround(unit)`.
  ([UnitLoader.cpp:74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L74) — `VERIFIED_SOURCE`.)
- `CUnit::PreInit` выбирает `moveType = MoveTypeFactory::GetMoveType(this, unitDef)`, `commandAI =
  CUnitLoader::NewCommandAI(this, unitDef)` и размещает скрипт (`CUnitScriptFactory`); `PostInit` завершает
  инициализацию, добавляет юнит в `unitHandler`/команду, вызывает `eventHandler.UnitCreated`/`UnitFinished` при
  необходимости ([Unit.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L323) — `VERIFIED_SOURCE`).
- Удаление: `CUnit::ForcedKillUnit`/`Killed` помечают `isDead`, `deathScriptFinished`; `CUnitHandler::Update()`
  начинает с `DeleteUnits()` (удаление тех, у кого `deathScriptFinished`), затем `QueueDeleteUnits()` собирает
  новых мёртвых; `DeleteUnit` вызывает `RenderUnitDestroyed`, убирает из `activeUnits`/`unitsByDefs`, освобождает
  ID (`FreeID`), обнуляет `units[id]`, освобождает память пула (`unitMemPool.free`) и уничтожает ECS-сущность
  (`Sim::registry.destroy`). `GarbageCollectUnit(id)` используется Lua `Spring.DestroyUnit` (нельзя во время
  `inUpdateCall`). ([UnitHandler.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L226), [UnitHandler.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L277) — `VERIFIED_SOURCE`).
- Публичные методы обновления: `CUnit::Update()` (обычное движение/ресурсы/состояния), `CUnit::SlowUpdate()`
  (раз в 15 кадров: `DoWaterDamage`, движение, `commandAI->SlowUpdate`, `UpdateCloak`, `kamikaze`, и т.п.),
  `CUnit::UpdateWeapons()`, `SlowUpdateWeapons()`, `UpdateState()`/`UpdateWeaponVectors()` (параллельно-безопасная
  часть), `UpdatePrevFrameTransform()` ([Unit.cpp:704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L704), [Unit.cpp:1071](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1071) — `VERIFIED_SOURCE`).

### 4.2 Фичи

- `CFeatureHandler::Init` резервирует `features.resize(MAX_FEATURES, nullptr)`, `idPool.Expand(0, MAX_FEATURES)`;
  `LoadFeaturesFromMap()` читает фичи из `readMap->GetFeatureInfo` и вызывает `LoadFeature(params)`
  ([FeatureHandler.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L37), [FeatureHandler.cpp:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64) — `VERIFIED_SOURCE`).
- `LoadFeature` проверяет `CanAddFeature`, выделяет `featureMemPool.alloc<CFeature>()`, создаёт ECS-сущность,
  вызывает `Initialize(params)` (регистрирует в `AddFeature`/`InsertActiveFeature`). Удаление — `DeleteFeature`
  (помечает `deleteMe` и `SetFeatureUpdateable`), фактическое удаление в `Update()`.
- `FeatureHandler::Update()` обновляет фичи и удаляет помеченные; фичи могут создавать wreckage (`CreateWreckage`).

### 4.3 Снаряды и оружие

- `CProjectileHandler::Init` (`ProjectileHandler.cpp:76`) инициализирует контейнеры `projectiles[2]`
  (synced/unsynced), пулы и лимиты частиц (`MaxParticles=10000`, `MaxNanoParticles=2000`).
- `AddProjectile(p)` добавляет снаряд (с отложенным `CreateProjectile` для созданных во время коллизий);
  `DestroyProjectile` вызывает `RenderProjectileDestroyed`, для synced — `ProjectileDestroyed`, удаляет из
  контейнера и освобождает `projMemPool` ([ProjectileHandler.cpp:288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L288), [ProjectileHandler.cpp:299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L299) — `VERIFIED_SOURCE`).
- `CProjectileHandler::Update()`: `CheckCollisions()` (unit/feature/shield/ground) → `UpdateProjectiles()`
  (synced в основном потоке, unsynced `for_mt_chunk`) → `groundFlashes`/`flyingPieces` → подсчёт частиц
  ([ProjectileHandler.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L328) — `VERIFIED_SOURCE`).
- `CWeaponLoader` (`rts/Sim/Weapons/WeaponLoader.*`) создаёт оружие из `UnitDefWeapon` (placement new в
  `weaponMemPool`), связывает его с `CUnit`; `CWeapon` обновляется в `CUnit::UpdateWeapons()`/`SlowUpdateWeapons()`
  и создаёт `CWeaponProjectile` через `WeaponProjectileFactory` (`rts/Sim/Projectiles/WeaponProjectiles/`).

## 5. ECS и системы

- `Sim::registry` — `entt::registry` (`rts/Sim/Ecs/Registry.h`), создаётся/уничтожается `Sim::ClearRegistry()` и
  используется для сущностей юнитов/фич (`entityReference` в `CUnit`/`CFeature`). `Sim::systemUtils` и
  `Sim::systemGlobals` — вспомогательные ECS-обёртки ([Registry.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Ecs/Registry.h#L11) — `VERIFIED_SOURCE`).
- Системы движения (`GroundMoveSystem`, `GeneralMoveSystem`, `UnitTrapCheckSystem`) вызываются из
  `CUnitHandler::UpdateUnitMoveTypes()` (`rts/Sim/MoveTypes/Systems/*`); это не означает, что вся симуляция
  переведена на ECS — основное состояние по-прежнему в `CUnit`/`CFeature`.

## 6. Ограничения и замечания

| Тема | Деталь | Статус |
|---|---|---|
| Пул юнитов предполагает максимальный размер | `LargestDerivedFromCUnit` — union из `CBuilder`, `CFactory`, `CExtractorBuilding`; при добавлении нового более крупного наследника нужно обновить union и `static_assert` в `MoveTypeFactory`/`CUnitLoader` | `VERIFIED_SOURCE` ([UnitMemPool.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitMemPool.h#L13), [MoveTypeFactory.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L15)) |
| ID юнитов/фич | `GetUnit(id)` проверяет `id < MaxUnits()`; `MaxUnits()` — сумма лимитов команд, а не всегда `MAX_UNITS`; функции Lua обычно валидируют ID через `LuaUtils::GetUnit`/`IsValidUnitID` | `VERIFIED_SOURCE` ([UnitHandler.h:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.h#L56)) |
| Удаление во время обновления | `CUnitHandler::DeleteUnits()` вызывается в начале `Update()`; `GarbageCollectUnit` запрещён при `inUpdateCall`; снаряды могут добавляться/удаляться во время итерации (используется индексный цикл) | `VERIFIED_SOURCE` ([UnitHandler.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L226), [ProjectileHandler.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L166)) |
| Память | Пулы фиксированного размера; переполнение `StaticMemPool` ассертит `can_alloc()`, `FixedDynMemPool` возвращает `nullptr` при исчерпании чанков | `VERIFIED_SOURCE` ([MemPoolTypes.h:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L296)) |
| Визуализация | `CUnitDrawer`/`CFeatureDrawer`/`CProjectileDrawer` — отдельные unsynced-подсистемы; не храните в них synced-состояние | см. [rendering-loop.md](rendering-loop.md) |

## 7. Типичные ошибки

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| Игра падает при создании юнита/снаряда | Исчерпан `StaticMemPool` (`assert(can_alloc())`) или превышен лимит `MAX_*` | Проверьте `MAX_UNITS`/`MAX_FEATURES`/`MAX_PROJECTILES` и пулы; не создавайте объекты `new` в обход пулов |
| Ошибка компиляции после добавления наследника `CUnit` | `LargestDerivedFromCUnit`/inline-буферы не вмещают новый класс | Обновите union и `static_assert` в `UnitMemPool`/`MoveTypeFactory`/`CUnitLoader` |
| Юнит не удаляется/остаётся в списках | Удаление происходит в `DeleteUnits()`/`Update()`; `GarbageCollectUnit` запрещён при `inUpdateCall` | Проверяйте `deathScriptFinished`/`isDead` и порядок удаления; не удаляйте юнита внутри его же `Update` |
| `GetUnit(id)`/Lua возвращает не тот юнит или `nil` | `MaxUnits()` — сумма лимитов команд, ID освобождаются/переиспользуются | Валидируйте ID через `LuaUtils::GetUnit`/`IsValidUnitID`, не полагайтесь на `id < MAX_UNITS` |
| Снаряд теряется/добавляется дважды | Мутация контейнера во время итерации/коллизий | Учитывайте отложенное добавление (`AddProjectile` во время коллизий) и индексные циклы `ProjectileHandler` |
| Утечка/двойное удаление при reload | Пул/ECS-реестр не очищены или очищены не в том порядке | `KillSimulation()` вызывает `Sim::ClearRegistry()` и освобождает пулы; следуйте порядку `KillSimulation`/`LoadSimulation` |

## 8. Связанные материалы

- [simulation-loop.md](simulation-loop.md) — где и в каком порядке обновляются юниты/фичи/снаряды.
- [class-hierarchy.md](class-hierarchy.md) — иерархии классов и подклассов.
- [../units/index.md](../units/index.md), [../weapons/index.md](../weapons/index.md), [../projectiles/index.md](../projectiles/index.md), [../features/index.md](../features/index.md) — геймплейные руководства.
- [../memory-management/index.md](../memory-management/index.md) — пулы и лимиты памяти.
- [../engine-development/adding-definition-tag.md](../engine-development/adding-definition-tag.md) — поля определений.
- [extension-points.md](extension-points.md) — добавление собственных типов/фабрик.

## Следующий шаг

[Перейти к виртуальной файловой системе (VFS) →](vfs.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Sim/Objects/{WorldObject,SolidObject,SolidObjectDef}.{h,cpp}`, `rts/Sim/Units/*`, `rts/Sim/Features/*`, `rts/Sim/Projectiles/*`, `rts/Sim/Weapons/*`, `rts/Sim/Misc/GlobalConstants.h`, `rts/Sim/Misc/SimObjectIDPool.h`, `rts/Sim/Ecs/Registry.h`, `rts/Sim/Units/UnitMemPool.h`, `rts/Sim/Features/FeatureMemPool.h`, `rts/Sim/Projectiles/ProjectileMemPool.h`, `rts/Sim/Weapons/WeaponMemPool.h`.

    Ключевые ссылки: [WorldObject.h:25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/WorldObject.h#L25), [SolidObject.h:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L56), [Unit.h:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L65), [Unit.h:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L306), [Feature.h:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.h#L23), [ExpGenSpawnable.h:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExpGenSpawnable.h#L17), [Projectile.h:26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.h#L26), [Weapon.h:27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.h#L27), [MoveTypeFactory.cpp:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L23), [MoveTypeFactory.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L15), [UnitDef.h:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L71), [UnitDefHandler.h:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.h#L16), [UnitDefHandler.h:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.h#L30), [GlobalConstants.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114), [GlobalConstants.h:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L115), [GlobalConstants.h:116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L116), [GlobalConstants.h:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L126), [GlobalConstants.h:118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L118), [UnitMemPool.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitMemPool.h#L13), [FeatureMemPool.h:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureMemPool.h#L9), [ProjectileMemPool.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileMemPool.h#L10), [WeaponMemPool.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponMemPool.h#L11), [UnitHandler.cpp:61](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L61), [UnitHandler.cpp:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L86), [UnitHandler.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L226), [UnitHandler.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L277), [UnitHandler.h:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.h#L56), [UnitLoader.cpp:74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L74), [Unit.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L323), [Unit.cpp:704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L704), [Unit.cpp:1071](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1071), [FeatureHandler.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L37), [FeatureHandler.cpp:64](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64), [ProjectileHandler.cpp:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L76), [ProjectileHandler.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L166), [ProjectileHandler.cpp:288](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L288), [ProjectileHandler.cpp:299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L299), [ProjectileHandler.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L328), [Registry.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Ecs/Registry.h#L11), [MemPoolTypes.h:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L296).

    Статус: иерархия, лимиты, пулы, загрузчики и ECS — `VERIFIED_SOURCE`; сборка/запуск не выполнялись. Учтено, что `MaxUnits()` — сумма лимитов активных команд, а не всегда `MAX_UNITS`.
