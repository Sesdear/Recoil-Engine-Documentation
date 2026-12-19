# Память и утечки

Инструменты и подходы для диагностики роста памяти в Recoil Engine 2026.11.11.
Реальных измерений утечек не выполнялось; всё ниже — описание возможностей
исходников и честные ограничения.

## Как устроена память

- **Нативный аллокатор:** `USE_MIMALLOC` по умолчанию `TRUE`; `MemoryOverride.cpp`
  переопределяет `malloc/calloc/realloc/free/aligned_alloc` и глобальные
  `operator new/delete` на функции mimalloc (`mi_malloc`/`mi_free`/...).
  CMake в `rts/lib/CMakeLists.txt` отключает встроенный override mimalloc
  (`MI_OVERRIDE OFF`) и подключает `mimalloc-static`
  ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672),
  [`MemoryOverride.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp),
  [`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L1-L40)).
- **Пулы объектов:** `UnitMemPool`, `WeaponMemPool`, `FeatureMemPool`,
  `ProjectileMemPool` (`rts/Sim/*/...MemPool.h`), `TextureMemPoolSize`
  (default 512; 0 = отключить), `UseLuaMemPools` (default 1),
  `LuaMemPool` для Lua VM.
- **Lua-память:** общий лимит `system.LuaAllocLimit` (modrule, default
  1536 MiB на все Lua-состояния); при превышении пишется `[OOM] synced=...`,
  в synced-контексте игра может аварийно завершиться. GC управляется движком
  (`LuaGarbageCollection*`, `Spring.GarbageCollectCtrl`); подробнее —
  [../lua/memory-gc.md](../lua/memory-gc.md).
- **Текстурные битмапы/VRAM:** Tracy-сборки показывают графики памяти
  (`VRAM: textures/buffers/renderbuffers/driver used/process usage...` в
  сборках с поддержкой GPU-метрик; см. PR-заметки
  [`doc/pr-changelogs/3576.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs/3576.md)).

## Встроенная диагностика

| Инструмент | Что даёт | Источник |
|---|---|---|
| `Spring.GetLuaMemUsage()` | 8 значений: handle-global KB/kilo-allocs, unsynced/synced global KB/kilo-allocs | [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L674-L722) |
| `Spring.GetSyncedGCInfo(collectGC?)` | footprint synced GC-потока в KB; при `true` форсирует полный GC | [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5502-L5527) |
| `[LuaMemPool::LogStats]` в логе | Статистика пула Lua при закрытии контекста | [`LuaMemPool.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.cpp#L217-L247) |
| `Spring.GarbageCollectCtrl(...)` | Настройка бюджета GC для текущего unsynced-контекста | [`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4473-L4502) |
| `CBufferedArchive` dtor log | `bytes cached in N files` для архива | [`BufferedArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/BufferedArchive.cpp#L12-L28) |
| `CTimeProfiler` GC timers | `Lua::CollectGarbage::Synced/Unsynced` | [`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L119-L127) |
| Tracy (если собран с `TRACY_ENABLE` / `TRACY_PROFILE_MEMORY`) | Трассировка аллокаций/памяти, VRAM-графики | [`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L182-L201) |

> У mimalloc есть собственные внутренние счётчики, но в pinned исходниках
> **не найдено** готового Lua/CLI-интерфейса для вывода `mi_stats` из движка.
> Не рассчитывайте на встроенную команду статистики mimalloc (`PARTIAL`).

## Внешние инструменты

### AddressSanitizer (`USE_ASAN=ON`)

CMake добавляет `-fsanitize=address -fPIC -fno-omit-frame-pointer -fno-optimize-sibling-calls -O2` и линкует ASan; в mimalloc включается `MI_TRACK_ASAN`
([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L284-L299),
[`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L18-L26)).
В 2026.09 было добавлено требование power-of-2 alignment для анализа ASan
([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L119-L124)).

```bash
cmake -B build-asan -DCMAKE_BUILD_TYPE=RELWITHDEBINFO -DUSE_ASAN=ON
cmake --build build-asan -j
ASAN_OPTIONS=detect_leaks=1:abort_on_error=0 ./build-asan/spring-headless ... 
```

Статус: команда не проверялась; ASan LeakSanitizer может не работать с
некоторыми драйверами/сборками (`PARTIAL`). Для рендера под ASan может
потребоваться отключение проверки утечек драйвера
(`ASAN_OPTIONS=detect_leaks=0`) — это общий совет, а не гарантия.

### Valgrind (`USE_VALGRIND=ON`)

`USE_VALGRIND=ON` требует найденный Valgrind в CMake, добавляет `-DUSE_VALGRIND`
и `MI_TRACK_VALGRIND` для mimalloc
([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L331-L339),
[`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L18-L26)).
Запуск (пример):

```bash
valgrind --leak-check=full --show-leak-kinds=definite --log-file=valgrind.log \
  ./build-vg/spring-headless --isolation --isolation-dir /path/to/data startscript.txt
```

Valgrind сильно замедляет движок и может конфликтовать с OpenGL-драйверами;
для проверки логики/симуляции используйте headless (`PARTIAL`).

### `tools/scripts/memleaks_annotate.py` — устаревший скрипт

Файл `tools/scripts/memleaks_annotate.py` предназначен для аннотации
`memleaks.log` от старого аллокатора **mmgr** (адреса стеков → `addr2line`/
`gdb` + `c++filt`). Он написан на Python 2 (`print` как statement, `xrange`,
`file()`), поэтому в Python 3 **не запустится без портирования**; в pinned
исходниках движка не найдено подключения mmgr, который бы генерировал
`memleaks.log` ([`memleaks_annotate.py`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/scripts/memleaks_annotate.py#L1-L20)).
Не используйте его как штатный инструмент для 2026.11.11 без адаптации.

### Микробенчмарки памяти в `test/other`

- `test/other/benchmarkMemPoolTypes.cpp` — Google Benchmark для
  `StaticMemPool`/`FixedDynMemPool` (размеры объектов 64/128/752/1472 байта);
  таргет `benchmarkMemPoolTypes` в `test/CMakeLists.txt` при сборке тестов.
- `test/other/benchmarkMimalloc.cpp` — Catch2 benchmark-тесты аллокаций
  mimalloc (Tiny/Small/Medium/Large/Huge, batch, random, calloc, realloc,
  aligned, mixed).
- `test/other/testMemPoolTypes.cpp` — тесты корректности пулов.

Это тесты/бенчмарки аллокаторов, а не поиск утечек в игре; их результаты не
измерялись (`PARTIAL`).

## Причины роста памяти в Lua (типичные)

См. подробный список в [../lua/memory-gc.md](../lua/memory-gc.md):

- глобальные таблицы/истории без очистки в `GG`/`WG` и виджетах;
- замыкания/таймеры/`Script.DelayByFrames`, удерживающие большие таблицы;
- корутины unit-скриптов, ожидающие вечно;
- бесконечные кэши defs/позиций/событий;
- передача больших таблиц через `SendToUnsynced`/`SYNCED` (временные копии);
- генерация уникальных строк (интернируются Lua) в логах/ключах.

## План диагностики утечки

1. Воспроизведите рост на минимальном сценарии; измеряйте
   `Spring.GetLuaMemUsage()` и `Spring.GetSyncedGCInfo()` каждые N секунд,
   пишите в CSV.
2. Проверьте, растёт ли Lua-память после `/luarules reload`/`/luaui reload`
   (утечка в контексте) или только в рантайме (кэши/очереди).
3. Сравните `GetLuaMemUsage` с RSS процесса (внешний монитор): если растёт
   только RSS — ищите нативные аллокации (модели/текстуры/архивы/VBO),
   проверяйте `[LuaMemPool::LogStats]` и `CBufferedArchive` логи.
4. Для нативных утечек соберите ASan- или Valgrind-сборку и запустите
   headless-сценарий; для GPU-памяти используйте Tracy VRAM-графики и
   уменьшайте число ассетов для локализации.
5. Проверьте настройки `LuaAllocLimit`, `UseLuaMemPools`, `VFSCacheArchiveFiles`,
   `TextureMemPoolSize`, `LoadingMT=0`.

## Ограничения

- Измерения памяти не проводились (`PARTIAL`); точные цифры зависят от игры,
   карты, драйвера и сборки.
- `TRACY_PROFILE_MEMORY` замедляет игру и требует осторожности с raw `malloc`;
  при `USE_MIMALLOC=ON` учёт идёт через `MemoryOverride.cpp`, а `TraceMemory.cpp`
  не компилируется ([`rts/System/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/CMakeLists.txt#L1-L6)).
- OOM в synced-Lua — критическая ситуация: движок может завершить игру,
  чтобы не продолжать рассинхронизированную сессию.

## Связанные разделы

- [../lua/memory-gc.md](../lua/memory-gc.md)
- [../performance/level5-engine-source.md](../performance/level5-engine-source.md)
- [../performance/profiling.md](../performance/profiling.md)
- [cpp-crash.md](cpp-crash.md)

## Источники

`rts/System/MemoryOverride.cpp/.hpp`, `rts/System/Log/TracySink.cpp`,
`rts/System/TraceMemory.cpp`, `rts/Lua/LuaAllocState.h`, `LuaMemPool.cpp`,
`rts/System/CMakeLists.txt`, `CMakeLists.txt`, `rts/lib/CMakeLists.txt`,
`test/other/benchmarkMemPoolTypes.cpp`, `benchmarkMimalloc.cpp`,
`tools/scripts/memleaks_annotate.py`.
