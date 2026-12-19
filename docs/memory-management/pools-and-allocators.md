# Пулы и аллокаторы

Страница подробно разбирает аллокаторы и шаблоны пулов Recoil Engine `2026.11.11`: `mimalloc`, `smmalloc`, `StaticMemPool`, `FixedDynMemPool`, `DynMemPool`, `PassThroughPool` и конкретные объектные пулы. Она нужна C++-разработчику, который добавляет массовый объект или диагностирует переполнение/фрагментацию. Утверждения сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Глобальные аллокаторы

### 1.1 mimalloc

- CMake-опция `USE_MIMALLOC` (`default TRUE`, `CMakeLists.txt:672`); в `rts/lib/CMakeLists.txt` подключается
  `rts/lib/mimalloc` как статическая библиотека с `MI_OVERRIDE OFF`, `MI_BUILD_TESTS OFF`, `MI_BUILD_SHARED OFF`,
  `MI_BUILD_STATIC ON`; при `USE_ASAN`/`USE_VALGRIND` включаются `MI_TRACK_ASAN`/`MI_TRACK_VALGRIND`
  ([CMakeLists.txt:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672), [rts/lib/CMakeLists.txt:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L9) — `VERIFIED_SOURCE`).
- `MemoryOverride.cpp` при `USE_MIMALLOC` реализует `recoil::malloc/free/calloc/realloc/aligned_alloc/
  aligned_realloc/aligned_free/usable_size` через `mi_*` и переопределяет глобальные `operator new/delete`
  (включая `nothrow` и `[]`) через `mi_new`/`mi_free`; при `TRACY_ENABLE` дополнительно вызывает
  `TracyAlloc`/`TracyFree`. При `USE_MIMALLOC=OFF` используются inline-обёртки `std::malloc` и стандартные
  `operator new` ([MemoryOverride.hpp:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.hpp#L10), [MemoryOverride.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L16), [MemoryOverride.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L125) — `VERIFIED_SOURCE`).
- `aligned_alloc` в non-mimalloc ветке выравнивает размер вверх до кратного alignment; `aligned_realloc`
  использует `realloc` + `posix_memalign` при необходимости; `usable_size` — `malloc_usable_size`/`_msize`/`mi_usable_size`.

### 1.2 smmalloc

- `rts/lib/smmalloc` (обёртка `System/recoil-smmalloc.h` удаляет макрос `INLINE`, который загрязняет пространство
  имён) предоставляет `_sm_allocator_create(numBuckets, bucketSize)`, `_sm_malloc`, `_sm_free`, `_sm_realloc`;
  используется `PassThroughPool<NumBuckets, BucketSize>` в `MemPoolTypes.h` и `LuaMemPool` ([recoil-smmalloc.h:6](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/recoil-smmalloc.h#L6), [MemPoolTypes.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L19) — `VERIFIED_SOURCE`).
- `PassThroughPool`:
  `BUCKET_STEP = 16`, `INTERNAL_ALLOC_SIZE = BUCKET_STEP * NumBuckets`; `allocMem(size)` вызывает
  `_sm_malloc(space, size, 16)`, `alloc<T>` делает placement new; `isAllocInternal(p)` проверяет
  `space->GetBucketIndex(p) != -1`; `free<T>` вызывает `SafeDestruct` перед `freeMem`; `reAllocMem` — `_sm_realloc`.
  ([MemPoolTypes.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L19) — `VERIFIED_SOURCE`).

## 2. Шаблоны пулов (`rts/System/MemPoolTypes.h`)

| Шаблон | Стратегия | alloc/free | Особенности |
|---|---|---|---|
| `StaticMemPool<N, S, Alignment>` | `N` страниц фиксированного размера `S` в едином `std::array` (выделяется при создании объекта пула) | `indcs` — массив свободных индексов + `used_page_count`/`free_page_count`; `allocMem` возвращает страницу, `freeMem` зануляет её и кладёт индекс обратно | `can_alloc()` — есть свободная/неиспользованная страница; переполнение в `allocMem` — `assert(can_alloc())`; `clear()` зануляет все страницы; `reserve` — no-op; `alloc_size()`/`freed_size()`/`total_size()` |
| `FixedDynMemPool<S, N, K, Alignment>` | до `N` чанков по `K` страниц размера `S`, чанки (`std::unique_ptr<t_chunk_mem>`) выделяются по необходимости | `indcs` (резерв индексов), `num_chunks` растёт до `N`; `allocMem` при пустом `indcs` и `num_chunks==N` возвращает `nullptr` | `alloc<N*K>` — верхний предел; `freeMem` находит страницу по указателю (`offsetof`), зануляет; `clear()` пересобирает индексы; `can_alloc()` = `num_chunks < N || !indcs.empty()` |
| `DynMemPool<S, Alignment>` | неограниченное число страниц (`std::deque<page>`), таблица `unsynced_map<void*, size_t> table` | `allocMem` берёт индекс из `indcs` или добавляет страницу; `freeMem` находит по `table`, зануляет, возвращает индекс | `alloc_size()`/`freed_size()` — суммарно за жизнь; `mapped()`/`alloced()`; `clear()` очищает всё |
| `PassThroughPool<NumBuckets, BucketSize>` | обёртка над smmalloc | `allocMem`/`freeMem`/`reAllocMem` → `_sm_*`; `isAllocInternal` | Используется `LuaMemPool` (32, 16-байтные бакеты) |
| `StablePosAllocator<T>` | `std::vector<T>` + карты промежутков (`sizeToPositions`/`positionToSize`), компактизация при `>= ceil(0.025 * data.size())` | `Allocate/Free` с сохранением стабильных позиций | Не пул фиксированного размера; пример — хранение данных с индексами-позициями |

([MemPoolTypes.h:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L234), [MemPoolTypes.h:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L296), [MemPoolTypes.h:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L386) — `VERIFIED_SOURCE`.)

`TypesMemAlignment`/`TypesMemSize` вычисляют максимальные `alignof`/`sizeof` по перечню типов;
`StaticMemPoolT<N, T...>`/`FixedDynMemPoolT<N,K,T...>`/`DynMemPoolT<T...>` — псевдонимы с автоматическим размером
страницы и выравниванием ([MemPoolTypes.h:43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L43) — `VERIFIED_SOURCE`).

**Важно**: `StaticMemPool::allocMem` в `assert(can_alloc())` не возвращает `nullptr` — в release-сборке при
исчерпании страниц это UB/переполнение; `FixedDynMemPool` возвращает `nullptr`, и вызывающий код обязан
проверить (`CUnitHandler::CanAddUnit`, `ProjectileHandler` и т.п. проверяют лимиты/пулы).

## 3. Конкретные объектные пулы

| Пул | Тип (x86_64) | Тип (не-x86_64: ARM64 и др.) | Размер страницы / число | Где создаётся/очищается | Источник |
|---|---|---|---|---|---|
| `UnitMemPool unitMemPool` | `StaticMemPoolT<MAX_UNITS=32000, LargestDerivedFromCUnit>` (union `CBuilder`, `CFactory`, `CExtractorBuilding`) | `FixedDynMemPoolT<MAX_UNITS/1000, MAX_UNITS/32, LargestDerivedFromCUnit>` | страница = max sizeof наследников `CUnit`, выравнивание max align; capacity 32000 (или 32×1000) | `CUnitHandler::Init()` делает `unitMemPool.reserve(128)`; `Kill()` освобождает все юниты и `clear()`; `NewUnit` → `alloc<CBuilder/CFactory/CExtractorBuilding/CUnit>()`; `DeleteUnit` → `free` | [UnitMemPool.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitMemPool.h#L13), [UnitHandler.cpp:86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L86) |
| `FeatureMemPool featureMemPool` | `StaticMemPoolT<MAX_FEATURES=32000, CFeature>` | `FixedDynMemPoolT<MAX_FEATURES/1000, MAX_FEATURES/32, CFeature>` | `sizeof(CFeature)`/align | `FeatureHandler::Init()` `reserve(128)`; `LoadFeature` alloc; `Kill`/удаление — free; `clear` | [FeatureMemPool.h:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureMemPool.h#L9), [FeatureHandler.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L37) |
| `ProjMemPool projMemPool` | `StaticMemPool<MAX_PROJECTILES=128000, AlignUp(sizeof(CStarburstProjectile),16), 16>` | `FixedDynMemPool<AlignUp(sizeof(CStarburstProjectile),16), 128000/2000, 128000/64, 16>` | страница = размер самого большого снаряда (`CStarburstProjectile`) с выравниванием 16 | `ProjectileHandler::Init`/`CreateProjectile`/`DestroyProjectile`; `clear`/`Kill` | [ProjectileMemPool.h:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileMemPool.h#L10), [ProjectileHandler.cpp:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L76) |
| `WeaponMemPool weaponMemPool` | `StaticMemPool<MAX_UNITS*MAX_WEAPONS_PER_UNIT (1024000), AlignUp(sizeof(CPlasmaRepulser),8), 8>` | `FixedDynMemPool<..., (32000*32)/4000, (32000*32)/256, 8>` | страница = размер `CPlasmaRepulser` (максимальное оружие по размеру) | `CWeaponLoader`/пул при загрузке юнитов; комментарий в заголовке: `~742MB, way too big for 32-bit builds` (`DOCUMENTED` комментарий, не измерение) | [WeaponMemPool.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponMemPool.h#L11) |
| `LuaMemPool` | `PassThroughPool<32, 4*1024*1024>` | то же | 32 бакета × 16 байт шаг; shared/state-owned | `LuaMemPool::InitStatic`/`KillStatic`, `luaContextData` | [LuaMemPool.h:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L53) |
| `CBitmap` `TexMemPool` | `ITexMemPool::texMemPool` (`TexMemPool` или `TexNoMemPool`) | то же | `TexMemPool` — блочный/табличный пул для `AllocIdx`/`Free`/`Defrag`, размер `TextureMemPoolSize` MB (default 512); `TexNoMemPool` — прямой new/delete | `CBitmap::InitPool(size)` в `SpringApp::Init` (после GL) и `CBitmap::KillPool` в `Kill`; `CBitmap::Alloc`/`~CBitmap` | [SpringApp.cpp:112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112), [Bitmap.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L40), [Bitmap.cpp:317](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L317) |

## 4. Контейнеры и обёртки

- `spring::unordered_map`/`spring::unordered_set` (`rts/System/UnorderedMap.hpp`, `UnorderedSet.hpp`) —
  обёртки над `std::unordered_map/set` с кастомными аллокаторами/хэшами и алиасами `unsynced_map`/`unsynced_set`
  (последние явно помечают контейнеры, которые не должны итерироваться в synced-коде). `SpringHashMap.hpp`
  определяет `spring::HashMap` (вариант с фиксированным/кастомным хэшем).
- `spring::vector` (`rts/System/ContainerUtil.h`/`SafeVector`) — обёртка/утилиты (`VectorInsertUnique`,
  `VectorErase`, `VectorBackPop`) для контейнеров; `SafeVector` используется в сетевом `RawPacket` при
  `USE_SAFE_VECTOR`.
- `std::deque` — `CCommandQueue`, `outgoingData`, `activeFeatureIDs` и др.; `std::vector` — `activeUnits`,
  `unitDefsVector`, `features`/`projectiles` и т.д.
- `RawPacket` использует `new uint8_t[length]`/`delete[]` — глобальный allocator (mimalloc при включении).
- `CDemoRecorder` использует `std::string`-буферы с `reserve(8 * 1024 * 1024)` на поток — заметный статический
  запас памяти на клиент/сервер ([DemoRecorder.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L63) — `VERIFIED_SOURCE`).

## 5. Жизненный цикл и владение

- Пулы юнитов/фич/снарядов/оружия — глобальные статические объекты (`extern` в заголовках) с методами
  `alloc`/`free`/`clear`. `Kill()`/`KillSimulation()` вызывают `free`/`clear`; при `reload` те же глобальные
  объекты переиспользуются, поэтому `clear()` обязателен, иначе останутся «висящие» индексы.
- `UnitMemPool` хранит объекты, чей жизненный цикл управляется `CUnitHandler` (ID из `SimObjectIDPool`);
  `CUnit::entityReference` — сущность `Sim::registry`, уничтожается в `DeleteUnit` вместе с объектом.
- `LuaMemPool` — владение per `luaContextData`: при уничтожении контекста `ReleasePtr` возвращает пул в
  `gPools`; `KillStatic()` удаляет все пулы ([LuaMemPool.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L44) — `VERIFIED_SOURCE`).
- `CBitmap` владеет `memIdx` в `TexMemPool`; копирование/перемещение (`operator=`) переаллоцирует/освобождает
  индекс; `CBitmap::CanBeKilled()` проверяет отсутствие активных аллокаций перед `KillPool()`.

## 6. Тесты и бенчмарки

- `test/other/testMemPoolTypes.cpp` — unit-тесты для `StaticMemPoolT`, `FixedDynMemPoolT`, `DynMemPoolT`
  (заполнение, переиспользование LIFO, `clear`, `alloced`/`mapped`).
- `test/other/benchmarkMemPoolTypes.cpp` — бенчмарки (Google Benchmark) для `StaticMemPool`/`FixedDynMemPool` с
  размерами страниц 64/128/752/1472 байта.
- `test/other/benchmarkMimalloc.cpp` — сравнение `std::malloc/free` и `mi_malloc/mi_free` на размерах 16..64KB.
- Никаких утверждений о результатах этих тестов/бенчмарков в документации нет: они не запускались при
  подготовке (`UNVERIFIED` для производительности, `VERIFIED_SOURCE` для наличия тестов).

## 7. Типичные ошибки

| Ошибка | Последствия | Как правильно |
|---|---|---|
| Считать, что `StaticMemPool::allocMem` вернёт `nullptr` при переполнении | В release `assert(can_alloc())` отключён, возможен выход за границы | Проверяйте лимиты/`can_alloc()` до аллокации или используйте `FixedDynMemPool` с проверкой |
| Не освобождать/не очищать пул при `Kill()`/`reload` | «Висящие» индексы и занятые страницы | Вызывайте `clear()`/`free()` в жизненном цикле; см. §5 |
| Ожидать, что `DynMemPool` так же быстр, как `StaticMemPool` | `DynMemPool` ищет страницу по указателю в `unsynced_map` | Для горячих объектов — `StaticMemPool`/`FixedDynMemPool` |
| Считать `TextureMemPoolSize` лимитом VRAM | Это пул RAM для `CBitmap` | VRAM контролируйте отдельно (Tracy/`GetVidMemUsage`) |
| Забыть про `aligned_alloc` при выравнивании | Неверное выравнивание для SIMD/типов | Используйте `recoil::aligned_alloc`/`aligned_free` и соответствующие аллокаторы |
| Вызывать `CBitmap::KillPool` при живых битмапах | Активные аллокации в уничтожаемом пуле | Проверяйте `CBitmap::CanBeKilled()` |

## Связанные материалы

- [Управление памятью: обзор](index.md)
- [Lua GC и `LuaMemPool`](lua-gc.md)
- [Локальность данных и кэш](cache-locality.md)
- [Лимиты памяти](limits.md)
- [Производительность: уровень 5 (C++)](../performance/level5-engine-source.md)
- [Отладка утечек памяти](../debugging/memory-leaks.md)

## Следующий шаг

Перейдите к вопросам локальности данных и кэша: [Локальность данных и кэш](cache-locality.md).

??? info "Источники и проверка достоверности"

    Утверждения о классах, шаблонах и конфигурации сверены с pinned-коммитом
    `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`). Производительность пулов не измерялась
    (`UNVERIFIED` для бенчмарков).

    Источники: `rts/System/MemPoolTypes.h`, `rts/System/recoil-smmalloc.h`, `rts/System/MemoryOverride.{cpp,hpp}`,
    `rts/System/SpringHashMap.hpp`, `rts/System/UnorderedMap.hpp`, `rts/System/UnorderedSet.hpp`,
    `rts/System/ContainerUtil.h`, `rts/Sim/Units/UnitMemPool.h`, `rts/Sim/Features/FeatureMemPool.h`,
    `rts/Sim/Projectiles/ProjectileMemPool.h`, `rts/Sim/Weapons/WeaponMemPool.h`,
    `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Features/FeatureHandler.cpp`, `rts/Sim/Projectiles/ProjectileHandler.cpp`,
    `rts/Lua/LuaMemPool.{h,cpp}`, `rts/Rendering/Textures/Bitmap.cpp`, `rts/lib/CMakeLists.txt`,
    `test/other/testMemPoolTypes.cpp`, `test/other/benchmarkMemPoolTypes.cpp`, `test/other/benchmarkMimalloc.cpp`.
