# Управление памятью: обзор

> Источники: `rts/System/MemoryOverride.{cpp,hpp}`, `rts/System/MemPoolTypes.h`, `rts/System/recoil-smmalloc.h`,
> `rts/lib/{mimalloc,smmalloc}`, `rts/System/SpringHashMap.hpp`, `rts/System/UnorderedMap.hpp`,
> `rts/Lua/LuaMemPool.*`, `rts/Lua/LuaAllocState.h`, `rts/Lua/LuaUser.cpp` (в `rts/lib/lua/include/LuaUser.cpp`),
> `rts/Rendering/Textures/Bitmap.*`, `rts/Sim/Units/UnitMemPool.h`, `rts/Sim/Features/FeatureMemPool.h`,
> `rts/Sim/Projectiles/ProjectileMemPool.h`, `rts/Sim/Weapons/WeaponMemPool.h`,
> `rts/Sim/Units/UnitHandler.cpp`, `rts/Game/Game.cpp`. Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Общая картина

```mermaid
flowchart TB
  subgraph Alloc["Базовые аллокаторы"]
    MI["mimalloc (USE_MIMALLOC=ON по умолчанию)<br/>переопределяет operator new/delete<br/>recoil::malloc/free/aligned_alloc"]
    SM["smmalloc<br/>PassThroughPool (LuaMemPool) / _sm_allocator"]
    CRT["stdlib fallback (если USE_MIMALLOC=OFF)"]
  end
  subgraph Pools["Пулы объектов и контейнеров"]
    UnitPool["UnitMemPool (MAX_UNITS)"]
    FeatPool["FeatureMemPool (MAX_FEATURES)"]
    ProjPool["ProjMemPool (MAX_PROJECTILES)"]
    WeapPool["WeaponMemPool (MAX_UNITS*32)"]
    LuaPool["LuaMemPool (shared / per-state)"]
    TexPool["CBitmap TexMemPool (TextureMemPoolSize MB)"]
    Ecs["Sim::registry (entt) / std::vector / deque"]
  end
  subgraph Lua["Lua VM"]
    LuaState["lua_State + luaContextData<br/>allocState, gcCtrl"]
    GC["CollectGarbage (квантование GC)"]
  end
  MI --> Pools
  SM --> LuaPool
  MI --> LuaState
  LuaPool --> LuaState
  GC --> LuaState
  Pools --> Sim["Симуляция/рендер"]
  TexPool --> Render["Текстуры/битмапы"]
```

- **Глобальный аллокатор**: при `USE_MIMALLOC=ON` (CMake-опция, default `TRUE`, `CMakeLists.txt:672`) движок
  линкует `mimalloc-static`, `MI_OVERRIDE OFF` (собственный override) и в `MemoryOverride.cpp` заменяет
  глобальные `operator new/delete` на `mi_new`/`mi_free` (с `TracyAlloc`/`TracyFree` при `TRACY_ENABLE`);
  `recoil::malloc/free/calloc/realloc/aligned_alloc/aligned_realloc/aligned_free/usable_size` также
  перенаправляются в mimalloc. При `USE_MIMALLOC=OFF` используются stdlib-функции
  ([CMakeLists.txt:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672),
  [MemoryOverride.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L16),
  [MemoryOverride.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L125),
  [rts/lib/CMakeLists.txt:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L9) — `VERIFIED_SOURCE`).
- **`smmalloc`** (`rts/lib/smmalloc`, обёртка `System/recoil-smmalloc.h`) используется как бакетный аллокатор
  `PassThroughPool` в `LuaMemPool` (32 бакета, шаг 16 байт); включается в `engineCommonLibraries`/`dedicated`
  ([rts/CMakeLists.txt:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L55),
  [MemPoolTypes.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L19),
  [LuaMemPool.h:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L53) — `VERIFIED_SOURCE`).
- **Пулы фиксированного размера** для юнитов, фич, снарядов, оружия — `StaticMemPool`/`FixedDynMemPool` из
  `MemPoolTypes.h`; они размещают объекты placement new в заранее выделенных страницах и переиспользуют
  освобождённые слоты ([MemPoolTypes.h:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L234), [MemPoolTypes.h:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L296) — `VERIFIED_SOURCE`).
- **Пул Lua VM** — `LuaMemPool` (по умолчанию `UseLuaMemPools=true`), общий или на состояние; плюс лимит
  `SLuaAllocLimit::MAX_ALLOC_BYTES` (default 1536 MiB, переопределяется `modrules.lua` `system.LuaAllocLimit` в
  мегабайтах) ([LuaMemPool.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L13), [LuaAllocState.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [ModInfo.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L212) — `VERIFIED_SOURCE`).
- **Пул текстур/битмапов** `CBitmap::InitPool(TextureMemPoolSize)` — `TexMemPool` или `TexNoMemPool` (при 0),
  конфиг default 512 MB ([SpringApp.cpp:112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112), [Bitmap.cpp:94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L94), [Bitmap.cpp:1089](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1089) — `VERIFIED_SOURCE`).
- **Контейнеры**: движок использует `std::vector`/`std::deque`/`std::map` и собственные обёртки
  `spring::unordered_map`/`spring::unordered_set`/`spring::vector`/`spring::unsynced_map` (см.
  `rts/System/UnorderedMap.hpp`, `UnorderedSet.hpp`, `SpringHashMap.hpp`, `ContainerUtil.h`, `SafeVector`).
  Часть из них имеет `unsynced_*`-варианты, подчёркивающие, что контейнер не участвует в synced-итерации.
- **ECS**: `Sim::registry` (`entt::registry`) хранит сущности юнитов/фич (`entityReference`); это отдельный
  слой метаданных, не заменяющий поля C++-объектов ([Registry.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Ecs/Registry.h#L11) — `VERIFIED_SOURCE`).
- **Lua GC** координируется движком отдельно: GC остановлен вне `CLuaHandle::CollectGarbage`, см.
  [lua-gc.md](lua-gc.md).

## 2. Ключевые принципы и ограничения

1. **Фиксированные лимиты и пулы**: юниты/фичи/снаряды/оружие не выделяются через `new` на каждый объект (кроме
   placement new внутри страницы пула); превышение лимита — assert/`nullptr`/отказ создания. См.
   [pools-and-allocators.md](pools-and-allocators.md), [limits.md](limits.md).
2. **Освобождение инициализирует память**: `StaticMemPool::freeMem`/`FixedDynMemPool::freeMem`/`DynMemPool::freeMem`
   зануляют страницу/объект перед возвратом в список свободных — это защита от использования после free и
   очистка «грязных» данных, но стоит пропускной способности памяти ([MemPoolTypes.h:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L322), [MemPoolTypes.h:276](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L276) — `VERIFIED_SOURCE`).
3. **Владение**: симуляционные объекты принадлежат `CUnitHandler`/`CFeatureHandler`/`CProjectileHandler` и
   освобождаются в `Kill()`/`DeleteUnit()`/`DeleteUnits()`; Lua-состояния принадлежат `CLuaHandle`/`CSplitLuaHandle`.
   Пулы — глобальные/статические объекты (`unitMemPool`, `featureMemPool`, `projMemPool`, `weaponMemPool`) и
   очищаются в `Kill()`/`KillSimulation()` ([Game.cpp:867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L867), [UnitHandler.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L125) — `VERIFIED_SOURCE`).
4. **Потоки**: пулы объектов симуляции используются из главного потока (и `for_mt`-секций только для чтения/
   независимых вычислений); `LuaMemPool::AcquirePtr` защищён `gMutex` (вызывается из разных потоков при создании
   `LuaParser`/Lua-контекстов), `CloadLock`/`vfsMutex` и др. — см. [../multithreading/synchronization.md](../multithreading/synchronization.md).
5. **VRAM** отслеживается в `GL::VRAMTracker` (только при Tracy), а `TextureMemPoolSize` управляет **RAM-пулом
   битмапов**, а не VRAM; `Spring.GetVidMemUsage` сообщает оценку видеопамяти ([glVRAMTracker.h:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/glVRAMTracker.h#L1) — `VERIFIED_SOURCE`).
6. **Локализация**: `for_mt_chunk` ограничивает размер chunk'ов (например, 64 в `UnitHandler`), `StaticMemPool`
   выделяет страницы подряд в одном массиве, `Unit` хранит `CCommandAI`/`AMoveType`/скрипт inline в
   `usMemBuffer`/`amtMemBuffer`/`smtMemBuffer`/`caiMemBuffer`; подробности и осторожные рекомендации —
   [cache-locality.md](cache-locality.md).

## 3. Диагностика памяти

| Инструмент | Что показывает | Источник |
|---|---|---|
| `Spring.GetLuaMemUsage()` | Потребление текущего Lua-хэндла, глобальное, synced/unsynced (в KB и kilo-allocs) | [LuaUnsyncedRead.cpp:687](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L687) |
| `LuaMemPool::LogStats` | При разрушении `luaContextData` логирует статистику по хэндлу (int+/int-/ext аллокации, среднее время) | [LuaMemPool.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L210) |
| `Spring.GarbageCollectCtrl` | Управление шагами/временем GC текущего контекста | [LuaUnsyncedCtrl.cpp:4485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4485) |
| `/luagc` (`/luagccontrol`?) | `LuaGarbageCollectControlExecutor` — переключение режима GC (`1/f` vs `30/s`); фактическое имя команды — `LuaGCControl` | [UnsyncedGameCommands.cpp:1823](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1823) |
| `/debug` / `ProfileDrawer` | `CTimeProfiler` и статистика Lua-аллокаторов в профилировщике | `rts/Game/UI/ProfileDrawer.cpp:527`, `UnsyncedGameCommands.cpp:1490` |
| OOM Lua | `spring_lua_alloc_get_error` в `CGame::Update`: `[OOM] synced=1` → `gu->globalQuit=true`; fatal-лог | [Game.cpp:1217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1217), [LuaUser.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L239) |
| Tracy | `TracyAlloc`/`TracyFree` при `TRACY_ENABLE`; `GL::VRAMTracker` — память текстур/буферов | [MemoryOverride.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L125), [glVRAMTracker.h:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/glVRAMTracker.h#L1) |
| Тесты/бенчмарки | `test/other/testMemPoolTypes.cpp`, `benchmarkMemPoolTypes.cpp`, `benchmarkMimalloc.cpp` | `test/other/*` |
| Sanitizers/Valgrind | CMake `USE_ASAN`, `USE_VALGRIND`; `MI_TRACK_ASAN`/`MI_TRACK_VALGRIND` в `rts/lib/CMakeLists.txt` | [CMakeLists.txt:284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L284), [rts/lib/CMakeLists.txt:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L18) |

## 4. Страницы раздела

- [lua-gc.md](lua-gc.md) — `LuaMemPool`, `SLuaGarbageCollectCtrl`, квантование GC, тюнинг, утечки;
- [pools-and-allocators.md](pools-and-allocators.md) — `StaticMemPool`/`FixedDynMemPool`/`DynMemPool`/`PassThroughPool`,
  mimalloc, smmalloc, конкретные пулы и размеры;
- [cache-locality.md](cache-locality.md) — размещение объектов, inline-буферы, chunking, практические выводы;
- [limits.md](limits.md) — жёсткие лимиты и конфигурационные ограничения.

> Статус страниц: все утверждения о классах/константах/конфигах — `VERIFIED_SOURCE` по pinned-коммиту; численные
> оценки памяти (например, «~742 МБ» для `WeaponMemPool`) взяты из комментария в исходнике и помечены как
> комментарий (`DOCUMENTED`), а не измерение. Сборка/бенчмарки при подготовке не запускались.
