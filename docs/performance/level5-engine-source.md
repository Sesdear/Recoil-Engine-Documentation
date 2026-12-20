# Уровень 5: архитектура движка и узкие места C++

Обзор архитектурных особенностей Recoil Engine 2026.11.11, которые определяют
производительность и возможности оптимизации. Это анализ исходников pinned
commit, а не результаты профилирования; предложения по развитию помечены
`PARTIAL`.

## Детерминизм и поток симуляции

- Симуляция — **lockstep**: по сети передаются только входы/приказы, каждый
  клиент детерминированно воспроизводит состояние
  ([`netcode-overview.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)).
- `GAME_SPEED = 30`; `CGame::SimFrame()` входит в synced-секцию
  (`ENTER_SYNCED_CODE()`), увеличивает `gs->frameNum`, затем обновляет
  подсистемы и вызывает `eventHandler.GameFrame()`/`GameFramePost()`
  ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741-L1869)).
- Логически симуляция последовательна, но **не строго однопоточна**:
  - `CUnitHandler::UpdateUnits()` распараллеливает `UpdateState()` и
    `UpdateWeaponVectors()` через `for_mt_chunk(..., 1, 64)`
    ([`UnitHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L400-L456));
  - `SlowUpdate` юнитов идёт в одном потоке, но пересчёт bounding volume —
    `for_mt` ([`UnitHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L339-L385));
  - QTPFS использует фоновые потоки (`PathingThreadCount`, default 0 = все
    логические ядра) и `for_mt` в загрузке слоёв
    ([`QTPFS/PathManager.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L63-L70)).
  - Пул потоков: собственный `ThreadPool` с очередями `moodycamel::ConcurrentQueue`
    и настройкой `WorkerThreadCount` ([`ThreadPool.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44-L150)).
- Плавающая точка синхронизируемых вычислений контролируется `streflop`
  (`ENABLE_STREFLOP` по умолчанию TRUE и помечено «REQUIRED FOR MULTIPLAYER») и
  типами `SyncedFloat3`/`SyncedPrimitive`; `CMakeLists.txt` предупреждает, что
  пользовательские `C/CXX_FLAGS` «very likely not sync»
  ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L44-L64),
  [`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L439-L444),
  [`SyncedPrimitiveBase.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncedPrimitiveBase.h)).
- `SYNCCHECK` включён по умолчанию (`Required for online play!`) и ведёт
  32-битный rolling checksum присваиваний synced-переменных
  ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250-L253),
  [`SyncChecker.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.cpp)). В 2026.09 добавлена
  `FloatToHeading()` с assert при UB-конверсии для отлова различий x86/arm64
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L119-L124)).

> Следствие: любые изменения в C++ симуляции должны сохранять побитовую
> воспроизводимость на x86-64 и arm64 и проверяться `test/synctest`/`tools/sync-test`.

## Pathfinding

- Два бэкенда: HAPFS (`pathFinderSystem = 0`, по умолчанию) и QTPFS (`= 1`);
  NOP `-1` для редакторов ([`PFSTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/PFSTypes.h),
  [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L125-L148)).
- QTPFS хранит пути и поиски в EnTT-регистрах (`QTPFS::registry`,
  `externalRegistry`) с системами `RequestPathInternalSystem`,
  `RequeuePathsSystem`, `PathSpeedModInfoSystem`, `RemoveDeadPathsSystem`,
  `SyncUpdatedPathsSystem` и общим списком шаренных сегментов пути
  ([`QTPFS/Registry.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Registry.h),
  [`QTPFS/PathManager.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L174-L280)).
- В 2026.09 исправлена гонка между фоновыми потоками и новыми запросами путей:
  внешние запросы (от юнитов/Lua/AI) складываются во внешний регистр и
  переносятся во внутренний в sync-safe точке
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L154-L158)).
- Нагрузка регулируется `pfUpdateRateScale`, `qtMaxNodesSearched`,
  `qtMaxNodesSearchedRelativeToMapOpenNodes`, `qtRefreshPathMinDist`,
  `pfRepathDelayInFrames`, `pfRepathMaxRateInFrames`; см.
  [level3-engine-settings.md](level3-engine-settings.md) и
  [../configuration/modrules.md](../configuration/modrules.md).
- `CQuadField` — равномерная сетка квадов (`quadFieldQuadSizeInElmos`, default
  128 эльмов, степень двойки), индексы юнитов/фич/снарядов/repulser'ов; запросы
  `GetUnitsExact`, `GetSolidsExact`, `GetUnitsAndFeaturesColVol`, `MayHaveEnemyUnits`
  ([`QuadField.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h),
  [`QuadField.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L86)).

## ECS / EnTT: что реально используется

Вопреки старому комментарию в `EcsMain.h`, в 2026.11.11 EnTT используется
гибридно, а не «только как заготовка»:

- `rts/System/Ecs/EcsMain.h` подключает `lib/entt/src/entt/entt.hpp` и содержит
  закомментированные вспомогательные шаблоны `EcsMain` — это не единственное
  место использования.
- `rts/Sim/Ecs/Registry.cpp` создаёт глобальный `entt::registry Sim::registry`,
  `systemGlobals`, `systemUtils`, `saveLoadUtils`
  ([`Registry.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Ecs/Registry.cpp)).
- У `CSolidObject` есть `entt::entity entityReference`; `UnitLoader` и
  `FeatureHandler` создают/уничтожают сущности
  ([`SolidObject.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L333),
  [`UnitLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L107),
  [`FeatureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L114)).
- Компоненты/системы движения: `GroundMoveType`, `GeneralMoveType`,
  `UnitTrapCheck`, события `ChangeHeadingEvent`, `ChangeMainHeadingEvent`,
  `UnitCollisionEvents`, `FeatureCollisionEvents`, `UnitCrushEvents` и др.;
  `GroundMoveSystem`, `GeneralMoveSystem`, `UnitTrapCheckSystem`
  ([`rts/Sim/MoveTypes/Components`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/Components),
  [`GroundMoveSystem.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/Systems/GroundMoveSystem.cpp#L32-L160)).
- QTPFS имеет собственные реестры с кастомными traits для сущностей,
  совместимых с Lua-числами (23 бита мантиссы) — см.
  [`QTPFS/Registry.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Registry.h#L22-L37).
- Changelog 2026.09: EnTT обновлён с v3.10.2 до v3.16.0
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L121-L122)).

Это **гибрид**: большая часть юнитов/оружия/фич остаётся классическими
C++-объектами с `creg`-сериализацией, а EnTT обслуживает QTPFS и отдельные
подсистемы движения/событий. Полного перехода на ECS нет.

## SIMD и плавающая точка

- CMake требует 64-битную сборку и поддерживает x86-64/ARM64; по умолчанию
  применяются SSE-флаги с отключением AVX/FMA (и `-mfpmath=sse`)
  ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L100-L130),
  [`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L470-L520)).
  На ARM64 используется `sse2neon` (`-DSSE2NEON`), при этом в CMake явно
  закомментированы `SSE2NEON_PRECISE_*` с пометкой «They will cause desyncs!»
  ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L451-L460)).
- `xsimd` используется в вычислениях, связанных с картой/высотами:
  `ReadMap.cpp`, `SMFReadMap.cpp`, `ROAM/Patch.cpp`
  ([`ReadMap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L7),
  [`SMFReadMap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L5),
  [`ROAM/Patch.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/ROAM/Patch.cpp#L21)).
- Ручной SSE/интринсики: `Matrix44f.cpp` (умножение матриц/векторов),
  `SmoothHeightMesh.cpp` (максимумы высот), `FastMath.h` (`sqrtss`), `simd_compat.h`.
  В `QTPFS/Path.h` SIMD-код для AABB закомментирован.
- `streflop` (программная/контролируемая плавающая точка) подключён по умолчанию
  для воспроизводимости; `tools/sync-test` сравнивает результаты streflop между
  SSE/NEON/ARM64.
- В сторонних библиотеках SIMD есть в `xxhash` (SSE2/AVX2/AVX512/NEON) и
  `simdjson`.

## Память и аллокаторы

- `USE_MIMALLOC` по умолчанию `TRUE`; `MemoryOverride.cpp` переопределяет
  `malloc/calloc/realloc/free/aligned_alloc` и `operator new/delete` на
  `mi_*` ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672),
  [`MemoryOverride.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp)).
- Пулы объектов: `UnitMemPool`, `WeaponMemPool`, `FeatureMemPool`,
  `ProjectileMemPool` на базе `StaticMemPool`/`FixedDynMemPool`; `TextureMemPoolSize`
  для `Bitmap`; `LuaMemPool` для Lua VM (`UseLuaMemPools`).
- Структуры данных: `ChunkedArray`, `FreeListMap`, `CompactVector`,
  `moodycamel::ConcurrentQueue`, массивы `std::array` фиксированных размеров
  (`MAX_UNITS=32000`, `MAX_FEATURES=32000`, `MAX_PROJECTILES=128000`).

## Рендеринг

- `Draw()` отделён от `SimFrame()`; `worldDrawer.Update`, `UnitDrawer`,
  `S3DModelVAO`, `LuaObjectDrawer`, проект использует VBO/VAO/инстансинг,
  опциональные deferred-буферы и GL4-шейдеры.
- Частицы: `ProjectileDrawThreadedFill` (default true) генерирует геометрию в
  ThreadPool; `ProjectileDrawReuseWaterPasses` переиспользует проходы воды
  ([`ProjectileDrawer.cpp:50-51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L50-L51)).
- 2026.09 добавил `/dumpatlas`, `gl.DrawMiniMapIcons`, `gl.CopyImageSubData`,
  нативные GL4 nano-частицы; `allowCombinedMapRendering` (PR 3322) позволяет
  рисовать карту один раз при forward+deferred.
- GPU-зоны и VRAM-графики доступны в Tracy-сборках (см.
  [profiling.md](profiling.md)).
- Ограничение: рендер использует OpenGL (GLAD), а не Vulkan/D3D12; минимальные
  требования и проверки расширений — в [`GlobalRendering.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L880-L925).

## Потенциальные направления оптимизации (без изменения движка)

| Направление | Что уже есть | Что можно сделать в игре/конфиге | Оговорки |
|---|---|---|---|
| Lua | synced/unsynced, GC-бюджет, пулы | кэши, события, батчи, `table.new`, ограничение callin'ов | [level2-lua.md](level2-lua.md) |
| Pathfinding | HAPFS/QTPFS, sharing, фоновые потоки | `pathFinderSystem=1`, тюнинг `qtMaxNodesSearched`, меньше запросов | меняет правила матча/sync |
| Коллизии | QuadField, update rate | увеличить `quadFieldQuadSizeInElmos`/rate осторожно | точность vs CPU (`PARTIAL`) |
| Рендер | deferred, threading частиц, настройки качества | снижать тени/воду/траву/частицы, `MaxParticles`, `AllowCombinedMapRendering` | зависит от GPU |
| Модели | VBO/VAO, предзагрузка | меньше pieces, DDS-текстуры, атласы | визуальные компромиссы |
| Память | mimalloc, пулы, Tracy memory | лимиты кэшей, `LuaAllocLimit`, диагностика | [memory-leaks.md](../debugging/memory-leaks.md) |

### Идеи для доработки движка (`PARTIAL`, не реализованы)

- Расширение ECS/DoD на горячие циклы юнитов/снарядов с сохранением
  детерминированного порядка и сериализации `creg`.
- SIMD-векторизация независимых 3D-вычислений в симуляции с проверкой
  битовой эквивалентности на x86-64/arm64 (см.
  [techniques-simd-ecs-dod.md](techniques-simd-ecs-dod.md)).
- Асинхронная подготовка данных для рендера/звука без изменения synced-порядка.
- Профилирование конкретных подсистем перед любыми изменениями; без замеров
  приоритеты не определены.

## Типичные ошибки

| Ошибка | Почему рискованно | Как правильно |
|---|---|---|
| Считать, что симуляция строго однопоточная | `UpdateUnits`/`SlowUpdateUnits`/QTPFS используют `for_mt` | Учитывайте параллельные секции и детерминированную сборку результата |
| Уверять, что ECS уже заменил все объекты | EnTT используется гибридно (QTPFS, движение, события); юниты/оружие — классические C++-объекты с `creg` | Не переписывайте ядро на ECS без плана и измерений |
| Добавлять SIMD/`-march=native`/FMA в synced-код | Другой порядок округления → desync на x86-64/arm64 | Только с проверкой битовой эквивалентности (`tools/sync-test`, `test/synctest`) |
| Считать QTPFS полностью независимым от synced-порядка | Внешние запросы должны попадать в sync-safe точку (staging) | См. §Pathfinding; не создавайте сущности из фоновых потоков |
| Забыть про `creg`-сериализацию новых полей | Сохранения/загрузка могут потерять состояние | Регистрируйте поля/обновляйте `SaveLoadUtils` |
| Оптимизировать «горячие» места без профиля | Приоритеты подсистем зависят от карты/мода | Сначала `/debug`/Tracy, потом правки |

## Ограничения

- Все утверждения о «горячих» местах без цифр — гипотезы. Проверяйте
  `CTimeProfiler`/Tracy на своём сценарии (`PARTIAL`).
- Модификация C++ ядра выходит за рамки документации и требует проверки
  синхронизации, тестов (`test/synctest`, `tools/sync-test`) и сборки на обеих
  архитектурах.

## Связанные материалы

- [techniques-simd-ecs-dod.md](techniques-simd-ecs-dod.md),
  [bottlenecks.md](bottlenecks.md), [profiling.md](profiling.md)
- [../configuration/modrules.md](../configuration/modrules.md)
- [../networking/desync.md](../networking/desync.md)

## Следующий шаг

Изучите применимость SIMD/ECS/DoD/GPU/многопоточности и их риски для синхронизации: [Техники SIMD, ECS, DoD, GPU и MT](techniques-simd-ecs-dod.md).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Game/Game.cpp`, `rts/System/TimeProfiler.*`,
    `rts/System/Threading/ThreadPool.*`, `rts/Sim/Ecs/*`,
    `rts/Sim/Path/QTPFS/*`, `rts/Sim/MoveTypes/*`, `rts/Sim/Misc/QuadField.*`,
    `rts/Map/ReadMap.cpp`, `rts/Map/SMF/*`, `CMakeLists.txt`,
    `rts/System/MemoryOverride.cpp`, `doc/site/content/changelogs/changelog-2026-09.markdown`.
    Факты о коде — `VERIFIED_SOURCE`; предложения по развитию — `PARTIAL` (не реализованы и не измерялись).
