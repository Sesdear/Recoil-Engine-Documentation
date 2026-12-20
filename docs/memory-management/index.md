# Управление памятью: как устроена память движка

Этот раздел объясняет, как Recoil Engine `2026.11.11` выделяет и освобождает память: глобальный аллокатор, пулы объектов, пулы Lua и лимиты. Вы узнаете, как устроена память симуляции и Lua, получите практические рекомендации для модов и серверов, разберёте типичные ошибки и найдёте инструменты диагностики. Ссылки на исходники ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Что это такое

Память в движке распределена по нескольким уровням:

- **Глобальный аллокатор** — `mimalloc` (включается CMake-опцией `USE_MIMALLOC=ON`, по умолчанию), через который идут `operator new/delete` и обёртки `recoil::malloc/free/...`.
- **Пулы фиксированного размера** — заранее выделенные страницы под юниты, фичи, снаряды и оружие: объект создаётся placement new в готовом слоте, а не отдельным `new`.
- **Pools Lua** — `LuaMemPool` (по умолчанию включённых, `UseLuaMemPools=true`) поверх `smmalloc` для внутренних аллокаций Lua, плюс общий лимит памяти Lua.
- **Сборщик мусора Lua** — работает не автоматически во время вызова Lua, а отдельными шагами в `CollectGarbage` (см. [lua-gc.md](lua-gc.md)).

## Зачем это нужно

Мод с тысячами юнитов и снарядов легко упирается в лимиты: объектов больше, чем слотов в пуле; Lua-таблицы копятся в глобалах и приводят к `[OOM]`; рост кэша пакетов на сервере съедает RAM. Понимание уровней памяти помогает:

1. выбрать правильный пул/лимит для новой сущности (или не создавать её без нужды);
2. диагностировать рост памяти через `Spring.GetLuaMemUsage()` и логи;
3. не путать RAM-пул битмапов с видеопамятью.

## Как это работает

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

- **Глобальный аллокатор.** При `USE_MIMALLOC=ON` (CMake-опция, default `TRUE`) движок линкует `mimalloc-static` с `MI_OVERRIDE OFF` и в `MemoryOverride.cpp` заменяет глобальные `operator new/delete` на `mi_new`/`mi_free` (с `TracyAlloc`/`TracyFree` при `TRACY_ENABLE`).
  Функции `recoil::malloc/free/calloc/realloc/aligned_alloc/aligned_realloc/aligned_free/usable_size` также перенаправляются в mimalloc. При `USE_MIMALLOC=OFF` используются stdlib-функции ([CMakeLists.txt:672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672), [MemoryOverride.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L16), [MemoryOverride.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L125), [rts/lib/CMakeLists.txt:9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L9) — `VERIFIED_SOURCE`).
- **`smmalloc`.** Библиотека `rts/lib/smmalloc` (обёртка `System/recoil-smmalloc.h`) используется как бакетный аллокатор `PassThroughPool` в `LuaMemPool` (32 бакета, шаг 16 байт).
  Она включается в `engineCommonLibraries`/`dedicated` ([rts/CMakeLists.txt:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L55), [MemPoolTypes.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L19), [LuaMemPool.h:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L53) — `VERIFIED_SOURCE`).
- **Пулы фиксированного размера** для юнитов, фич, снарядов и оружия — `StaticMemPool`/`FixedDynMemPool` из `MemPoolTypes.h`.
  Они размещают объекты через placement new в заранее выделенных страницах и переиспользуют освобождённые слоты ([MemPoolTypes.h:234](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L234), [MemPoolTypes.h:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L296) — `VERIFIED_SOURCE`).
- **Пул Lua VM.** `LuaMemPool` (по умолчанию `UseLuaMemPools=true`) бывает общим или отдельным на состояние.
  Дополнительно действует лимит `SLuaAllocLimit::MAX_ALLOC_BYTES` (default 1536 MiB; переопределяется `modrules.lua` `system.LuaAllocLimit` в мегабайтах) ([LuaMemPool.h:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L13), [LuaAllocState.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [ModInfo.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L212) — `VERIFIED_SOURCE`).
- **Пул текстур/битмапов.** `CBitmap::InitPool(TextureMemPoolSize)` использует `TexMemPool` или `TexNoMemPool` (при 0); значение конфигурации по умолчанию — 512 MB ([SpringApp.cpp:112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112), [Bitmap.cpp:94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L94), [Bitmap.cpp:1089](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1089) — `VERIFIED_SOURCE`).
- **Контейнеры**: движок использует `std::vector`/`std::deque`/`std::map` и собственные обёртки `spring::unordered_map`/`spring::unordered_set`/`spring::vector`/`spring::unsynced_map` (см. `rts/System/UnorderedMap.hpp`, `UnorderedSet.hpp`, `SpringHashMap.hpp`, `ContainerUtil.h`, `SafeVector`). Часть из них имеет `unsynced_*`-варианты, подчёркивающие, что контейнер не участвует в synced-итерации.
- **ECS**: `Sim::registry` (`entt::registry`) хранит сущности юнитов/фич (`entityReference`); это отдельный слой метаданных, не заменяющий поля C++-объектов ([Registry.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Ecs/Registry.h#L11) — `VERIFIED_SOURCE`).
- **Lua GC** координируется движком отдельно: GC остановлен вне `CLuaHandle::CollectGarbage`, см. [lua-gc.md](lua-gc.md).

## Практические рекомендации

| Задача | Что делать | Где смотреть |
|---|---|---|
| Найти утечку Lua | Сравните `Spring.GetLuaMemUsage()` (8 значений: handle/global/synced/unsynced KB и число аллокаций) до/после события; ищите `[LuaMemPool::LogStats]` при разрушении хэндла | [lua-gc.md](lua-gc.md), [../lua/memory-gc.md](../lua/memory-gc.md) |
| Уменьшить пики GC | Настройте `LuaGarbageCollectionRunTimeMult`/`MemLoadMult`, `/luagccontrol 0|1`, `Spring.GarbageCollectCtrl` | [lua-gc.md](lua-gc.md), [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md) |
| Ограничить память Lua в моде | `system.LuaAllocLimit` в `modrules.lua` (MiB, default 1536); следите за OOM в логе | [limits.md](limits.md) |
| Диагностика пулов Lua | `UseLuaMemPools=0` отключает smmalloc-пулы и идёт через глобальный аллокатор | [lua-gc.md](lua-gc.md) |
| Узнать потребление текстур | `TextureMemPoolSize` (RAM-пул `CBitmap`, не VRAM); для VRAM — Tracy/`Spring.GetVidMemUsage` | [limits.md](limits.md), [pools-and-allocators.md](pools-and-allocators.md) |
| Не плодить объекты | Переиспользуйте пулы и контейнеры с `reserve`, не создавайте временные таблицы в hot path | [cache-locality.md](cache-locality.md), [../performance/level2-lua.md](../performance/level2-lua.md) |
| Понять лимит объектов | `MAX_UNITS=32000`, `MAX_FEATURES=32000`, `MAX_PROJECTILES=128000`, `MAX_WEAPONS_PER_UNIT=32`; `MaxUnits` в modoptions | [limits.md](limits.md) |

## Ключевые принципы и ограничения

1. **Фиксированные лимиты и пулы**: юниты/фичи/снаряды/оружие не выделяются через `new` на каждый объект (кроме placement new внутри страницы пула); превышение лимита — assert/`nullptr`/отказ создания. См. [pools-and-allocators.md](pools-and-allocators.md), [limits.md](limits.md).
2. **Освобождение инициализирует память.** `StaticMemPool::freeMem`/`FixedDynMemPool::freeMem`/`DynMemPool::freeMem` зануляют страницу или объект перед возвратом в список свободных. Это защищает от использования после free и очищает «грязные» данные, но требует дополнительной записи в память ([MemPoolTypes.h:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L322), [MemPoolTypes.h:276](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L276) — `VERIFIED_SOURCE`).
3. **Владение.** Симуляционные объекты принадлежат `CUnitHandler`/`CFeatureHandler`/`CProjectileHandler` и освобождаются в `Kill()`/`DeleteUnit()`/`DeleteUnits()`; Lua-состояния принадлежат `CLuaHandle`/`CSplitLuaHandle`. Глобальные и статические пулы (`unitMemPool`, `featureMemPool`, `projMemPool`, `weaponMemPool`) очищаются в `Kill()`/`KillSimulation()` ([Game.cpp:867](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L867), [UnitHandler.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L125) — `VERIFIED_SOURCE`).
4. **Потоки**: пулы объектов симуляции используются из главного потока (и `for_mt`-секций только для чтения/независимых вычислений); `LuaMemPool::AcquirePtr` защищён `gMutex` (вызывается из разных потоков при создании `LuaParser`/Lua-контекстов), `CloadLock`/`vfsMutex` и др. — см. [../multithreading/synchronization.md](../multithreading/synchronization.md).
5. **VRAM** отслеживается в `GL::VRAMTracker` (только при Tracy), а `TextureMemPoolSize` управляет **RAM-пулом битмапов**, а не VRAM; `Spring.GetVidMemUsage` сообщает оценку видеопамяти ([glVRAMTracker.h:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/glVRAMTracker.h#L1) — `VERIFIED_SOURCE`).
6. **Локализация**: `for_mt_chunk` ограничивает размер chunk'ов (например, 64 в `UnitHandler`), `StaticMemPool` выделяет страницы подряд в одном массиве, `Unit` хранит `CCommandAI`/`AMoveType`/скрипт inline в `usMemBuffer`/`amtMemBuffer`/`smtMemBuffer`/`caiMemBuffer`; подробности и осторожные рекомендации — [cache-locality.md](cache-locality.md).

## Типичные ошибки

| Симптом / ошибка | Причина | Как проверить и исправить |
|---|---|---|
| `attempt to call a nil value` на `collectgarbage()` в synced Lua | В synced-контексте `collectgarbage`/`gcinfo` удалены | Полагайтесь на движковый GC/`Spring.GarbageCollectCtrl` |
| Память Lua растёт, хотя юниты удаляются | Таблицы/замыкания остаются в `_G`/`GG`/`WG` или кэшах | `Spring.GetLuaMemUsage()`, `[LuaMemPool::LogStats]`, очищайте ссылки |
| `[OOM]` и завершение synced-игры | Превышен `LuaAllocLimit` (default 1536 MiB) или утечка | Ищите `[OOM]` в логе; проверьте `system.LuaAllocLimit`; устраните утечку |
| Ожидали, что `TextureMemPoolSize` ограничит VRAM | Это RAM-пул битмапов, а не видеопамять | Смотрите VRAM через Tracy/`GetVidMemUsage`, уменьшайте размеры текстур |
| Падение/порча при упоре в `StaticMemPool` | В release `assert(can_alloc())` отключён, переполнение — UB | Проверяйте лимиты/`CanAdd*`, не превышайте `MAX_*` |
| Память сервера растёт без остановки | `packetCache` не очищается при `canReconnect || allowSpecJoin` | Учитывайте кэш при планировании RAM, см. [limits.md](limits.md) |
| Много временных таблиц в hot path | Аллокации и давление на GC | Переиспользуйте таблицы, кэшируйте defs, см. [../performance/level2-lua.md](../performance/level2-lua.md) |

## Диагностика памяти

| Инструмент | Что показывает | Источник |
|---|---|---|
| `Spring.GetLuaMemUsage()` | Потребление текущего Lua-хэндла, глобальное, synced/unsynced (в KB и kilo-allocs) | [LuaUnsyncedRead.cpp:687](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L687) |
| `LuaMemPool::LogStats` | При разрушении `luaContextData` логирует статистику по хэндлу (int+/int-/ext аллокации, среднее время) | [LuaMemPool.cpp:210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L210) |
| `Spring.GarbageCollectCtrl` | Управление шагами/временем GC текущего контекста | [LuaUnsyncedCtrl.cpp:4485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4485) |
| `/luagccontrol` (`LuaGCControl`) | `LuaGarbageCollectControlExecutor` — переключение режима GC (`0` = `1/f`, каждый sim-кадр; `1` = `30/s`, 30 раз в секунду) | [UnsyncedGameCommands.cpp:1823](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1823) |
| `/debug` / `ProfileDrawer` | `CTimeProfiler` и статистика Lua-аллокаторов в профилировщике | `rts/Game/UI/ProfileDrawer.cpp:527`, `UnsyncedGameCommands.cpp:1490` |
| OOM Lua | `spring_lua_alloc_get_error` в `CGame::Update`: `[OOM] synced=1` → `gu->globalQuit=true`; fatal-лог | [Game.cpp:1217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1217), [LuaUser.cpp:239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L239) |
| Tracy | `TracyAlloc`/`TracyFree` при `TRACY_ENABLE`; `GL::VRAMTracker` — память текстур/буферов | [MemoryOverride.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp#L125), [glVRAMTracker.h:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/glVRAMTracker.h#L1) |
| Тесты/бенчмарки | `test/other/testMemPoolTypes.cpp`, `benchmarkMemPoolTypes.cpp`, `benchmarkMimalloc.cpp` | `test/other/*` |
| Sanitizers/Valgrind | CMake `USE_ASAN`, `USE_VALGRIND`; `MI_TRACK_ASAN`/`MI_TRACK_VALGRIND` в `rts/lib/CMakeLists.txt` | [CMakeLists.txt:284](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L284), [rts/lib/CMakeLists.txt:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L18) |

## Страницы раздела

- [lua-gc.md](lua-gc.md) — `LuaMemPool`, `SLuaGarbageCollectCtrl`, квантование GC, тюнинг, утечки;
- [pools-and-allocators.md](pools-and-allocators.md) — `StaticMemPool`/`FixedDynMemPool`/`DynMemPool`/`PassThroughPool`, mimalloc, smmalloc, конкретные пулы и размеры;
- [cache-locality.md](cache-locality.md) — размещение объектов, inline-буферы, chunking, практические выводы;
- [limits.md](limits.md) — жёсткие лимиты и конфигурационные ограничения.

??? info "Источники и проверка достоверности"

    Статус утверждений о классах/константах/конфигах — `VERIFIED_SOURCE` по pinned-коммиту
    `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Численные оценки памяти (например, «~742 МБ» для `WeaponMemPool`)
    взяты из комментария в исходнике и помечены как комментарий (`DOCUMENTED`), а не измерение. Сборка/бенчмарки при
    подготовке не запускались.

    Исходники: `rts/System/MemoryOverride.{cpp,hpp}`, `rts/System/MemPoolTypes.h`, `rts/System/recoil-smmalloc.h`,
    `rts/lib/{mimalloc,smmalloc}`, `rts/System/SpringHashMap.hpp`, `rts/System/UnorderedMap.hpp`,
    `rts/Lua/LuaMemPool.*`, `rts/Lua/LuaAllocState.h`, `rts/Lua/LuaUser.cpp` (в `rts/lib/lua/include/LuaUser.cpp`),
    `rts/Rendering/Textures/Bitmap.*`, `rts/Sim/Units/UnitMemPool.h`, `rts/Sim/Features/FeatureMemPool.h`,
    `rts/Sim/Projectiles/ProjectileMemPool.h`, `rts/Sim/Weapons/WeaponMemPool.h`,
    `rts/Sim/Units/UnitHandler.cpp`, `rts/Game/Game.cpp`.

## Связанные материалы

- [Многопоточность](../multithreading/index.md)
- [Производительность: уровни 1–5](../performance/index.md)
- [Бенчмарки](../benchmarks/index.md)
- [Lua: память и GC](../lua/memory-gc.md)
- [Отладка утечек памяти](../debugging/memory-leaks.md)

## Следующий шаг

Перейдите к методике измерения производительности и разбору узких мест: [Производительность](../performance/index.md).

<div class="lesson-nav" markdown>

[← Многопоточность](../multithreading/index.md){ .md-button }

[Далее: Производительность →](../performance/index.md){ .md-button .md-button--primary .lesson-next }

</div>
