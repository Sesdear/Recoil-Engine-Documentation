# Локальность данных и кэш

> Источники: `rts/System/MemPoolTypes.h`, `rts/Sim/Units/Unit.h`, `Unit.cpp`, `rts/Sim/Units/UnitHandler.cpp`,
> `rts/Sim/Units/UnitMemPool.h`, `rts/Sim/MoveTypes/MoveTypeFactory.cpp`, `rts/Sim/Units/UnitLoader.cpp`,
> `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Sim/Units/Scripts/UnitScriptEngine.cpp`,
> `rts/System/Threading/ThreadPool.h`, `rts/System/Misc/TracyDefs.h`. Pinned commit
> `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Факты о размещении данных в движке

1. **Объектные пулы — непрерывные массивы страниц.** `StaticMemPool<N,S,Alignment>` хранит
   `std::array<std::array<uint8_t,S>, N> pages` и `std::array<size_t,N> indcs`; `allocMem` отдаёт страницу из
   `indcs[--free_page_count]` (LIFO) или `used_page_count++` — т.е. повторное использование памяти локально по
   времени освобождения, а страницы одного пула лежат рядом в памяти
   ([MemPoolTypes.h:297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L297) — `VERIFIED_SOURCE`).
   `UnitMemPool`/`FeatureMemPool`/`ProjMemPool`/`WeaponMemPool` используют одинаковый размер страницы под
   максимальный тип (`LargestDerivedFromCUnit`, `CFeature`, `CStarburstProjectile`, `CPlasmaRepulser`).
2. **Inline-буферы внутри `CUnit`.** `CUnit` содержит `uint8_t usMemBuffer[sizeof(CLuaUnitScript)]`,
   `amtMemBuffer[sizeof(CGroundMoveType)]`, `smtMemBuffer[sizeof(CScriptMoveType)]`,
   `caiMemBuffer[sizeof(CBuilderCAI)]`; `MoveTypeFactory`/`CUnitLoader` делают placement new этих объектов прямо
   в буферах юнита. Это уменьшает число аллокаций и улучшает локальность, но увеличивает размер `CUnit`; при
   добавлении более крупного наследника `AMoveType`/`CCommandAI`/`CUnitScript` сработают `static_assert` в
   `MoveTypeFactory.cpp:15`/`CUnitLoader.cpp:54` ([Unit.h:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L306), [MoveTypeFactory.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L15), [UnitLoader.cpp:54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L54) — `VERIFIED_SOURCE`).
3. **Компактные ID-массивы и векторы.** `CUnitHandler` хранит `std::vector<CUnit*> units` (индекс = ID) и
   `std::vector<CUnit*> activeUnits` (плотный список для обновлений); `unitsByDefs` — векторы по командам/def.
   Итерация по `activeUnits` идёт по плотному массиву указателей, а объекты — в пуле. Аналогично
   `CFeatureHandler`/`CProjectileHandler` используют контейнеры `std::vector`/`std::deque`.
   ([UnitHandler.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L172), [UnitHandler.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L384) — `VERIFIED_SOURCE`).
4. **Удаление из `activeUnits` — `erase` (сдвиг указателей)**, вставка — `push_back`; при массовом удалении
   порядок и стоимость O(n) отражены в комментариях (`InsertActiveUnit` закомментированный вариант случайной
   вставки говорит о trade-off «разбить пиковую нагрузку SlowUpdate vs прыжки по памяти») ([UnitHandler.cpp:184](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L184) — `VERIFIED_SOURCE`).
5. **Chunking в многопоточных проходах.** `for_mt_chunk(b,e,f,minChunkSize,maxChunkSize)` режет диапазон на
   chunk'и, размер которых = `clamp(numElems/numThreads + ..., minChunkSize, maxChunkSize)`; `CUnitHandler`
   использует `maxChunkSize=64` для `UpdateState+UpdateWeaponVectors`, чтобы мелкие/крупные юниты распределялись
   равномернее и не было слишком больших последовательных участков
   ([ThreadPool.h:878](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L878), [UnitHandler.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L416) — `VERIFIED_SOURCE`).
   `CUnitScriptEngine::Tick` использует `for_mt(0, animating.size(), ...)` без chunking, затем последовательный
   проход по `animating` с `hash_combine` checksum — параллельная и последовательная части разделены.
6. **Порядок обхода**: `UpdateUnits()` выполняет `unit->Update()` последовательно в порядке `activeUnits`,
   затем параллельную часть и последовательную отправку событий `SendPhysicalStateEvents` в порядке `activeUnits`
   — это одновременно требование детерминизма событий и предсказуемого доступа к памяти. `SlowUpdateUnits()`
   обновляет порцию юнитов (`activeUnits.size()/15 + 1`) со скользящим курсором, что «размазывает» нагрузку
   SlowUpdate по кадрам, но нарушает чисто последовательный доступ к соседним юнитам
   ([UnitHandler.cpp:339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L339), [UnitHandler.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L384) — `VERIFIED_SOURCE`).
7. **Освобождение зануляет память**: `StaticMemPool::freeMem`/`FixedDynMemPool::freeMem`/`DynMemPool::freeMem`
   вызывают `std::memset(page, 0, ...)`; это повышает безопасность (нет stale data), но добавляет запись в
   кэш/память при каждом free. `StaticMemPool::clear()` зануляет весь пул.
   ([MemPoolTypes.h:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L322), [MemPoolTypes.h:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L350) — `VERIFIED_SOURCE`).
8. **`for_mt` использует recycled task group'ы** (`TaskPool` из 256 `shared_ptr` на каждый тип лямбды) —
   избегает аллокаций на каждый параллельный цикл, но каждая новая лямбда создаёт свой статический пул
   ([ThreadPool.h:740](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L740) — `VERIFIED_SOURCE`).

## 2. Практические выводы

| Задача | Рекомендация | Осторожность |
|---|---|---|
| Добавление частого объекта симуляции | Рассмотреть существующий пул (`MemPoolTypes.h`) вместо `new`; определить максимальный размер и выравнивание, проверить `static_assert` размера | `StaticMemPool` не проверяет переполнение в release; добавить проверку `can_alloc()`/лимит |
| Изменение `CUnit`/наследников | Помнить, что `CUnit` уже большой из-за inline-буферов; рост `CGroundMoveType`/`CBuilderCAI`/`CLuaUnitScript` требует обновления буферов и пересборки всего | Копирование `CUnit` запрещено/не используется; объекты живут только в пуле |
| Горячий параллельный цикл | Использовать `for_mt_chunk` с разумным `maxChunkSize`, чтобы уменьшить ложное разделение и дисбаланс; писать результаты в отдельный массив и агрегировать детерминированно | Не использовать `std::unordered_map`/`push_back` в параллельной секции; не бросать исключения |
| Много временных контейнеров | `std::vector` с `reserve` (как `unitMemPool.reserve(128)`), избегать частых аллокаций в кадре | Глобальный allocator — mimalloc (кэширует потоки), но аллокации в hot path всё равно дороги |
| Кэш-линии | Проверять размеры часто используемых структур (`sizeof(CUnit)`, `sizeof(CUnit*)` массивы), группировать горячие поля рядом; использовать `alignas` для SIMD/пулов | Не оптимизировать наугад без профилировщика/Tracy; в коде уже есть `TracyPlot`/`ZoneScoped` |
| Измерения | Включать Tracy (`TRACY_ENABLE`) и `RECOIL_DETAILED_TRACY_ZONING` для детальных зон; `TimeProfiler` показывает `Sim::*`, `Draw::*`, `Update::*` | `RECOIL_DETAILED_TRACY_ZONING` сам по себе добавляет накладные расходы (предупреждение в CMake) |

## 3. Ограничения и что не проверено

- В документации нет измерений cache-miss/скорости пулов: `benchmarkMemPoolTypes.cpp`/`benchmarkMimalloc.cpp`
  существуют, но не запускались при подготовке (`UNVERIFIED` для производительности).
- `StaticMemPool` хранит страницы как `std::array<std::array<uint8_t,S>,N>` — непрерывный блок, но `CUnit`-
  объекты в нём имеют фиксированный максимальный размер (union), даже если фактический тип меньше
  (`CUnit` vs `CBuilder`) — это цена отсутствия внешних аллокаций и простая индексация.
- `FixedDynMemPool`/`DynMemPool` разбивают память на чанки/страницы, поэтому локальность между чанками хуже;
  на ARM64 (где `StaticMemPool` заменён на `FixedDynMemPool`) поведение по памяти отличается от x86_64 —
  учитывайте это при кросс-платформенных изменениях (`UnitMemPool.h:24`, `FeatureMemPool.h:11`).
- `DynMemPool` использует `spring::unsynced_map<void*, size_t> table` для поиска страницы по указателю —
  `freeMem` делает хэш-поиск, а не арифметику по индексу; для горячих объектов предпочтительнее
  `StaticMemPool`/`FixedDynMemPool`.
