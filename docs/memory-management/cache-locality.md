# Локальность данных и кэш

Страница разбирает, как Recoil Engine `2026.11.11` размещает данные симуляции в памяти и как это влияет на кэш процессора и многопоточные проходы. Она нужна C++-разработчику, который меняет `CUnit`/пулы или пишет горячий цикл, и будет полезна мод-разработчику для понимания цены частых аллокаций. Все факты сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Что это такое

**Локальность данных** — насколько близко в памяти лежат объекты, которые обрабатываются вместе. Когда движок обходит массив юнитов подряд, процессор читает соседние кэш-линии эффективнее, чем при прыжках по указателям. В Recoil локальность достигается пулами фиксированного размера, плотными массивами и inline-буферами внутри `CUnit`.

## Как размещены данные в движке

### 1. Объектные пулы — непрерывные массивы страниц

`StaticMemPool<N,S,Alignment>` хранит массивы страниц `pages` и индексов `indcs`. При `allocMem` страница берётся из `indcs[--free_page_count]` (LIFO) или через `used_page_count++`:

- повторное использование памяти локально по времени освобождения;
- страницы одного пула лежат рядом в памяти ([MemPoolTypes.h:297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L297) — `VERIFIED_SOURCE`).

`UnitMemPool`/`FeatureMemPool`/`ProjMemPool`/`WeaponMemPool` используют одинаковый размер страницы под максимальный тип (`LargestDerivedFromCUnit`, `CFeature`, `CStarburstProjectile`, `CPlasmaRepulser`).

### 2. Inline-буферы внутри `CUnit`

`CUnit` хранит inline-буферы под часто создаваемые компоненты: `usMemBuffer[sizeof(CLuaUnitScript)]`, `amtMemBuffer[sizeof(CGroundMoveType)]`, `smtMemBuffer[sizeof(CScriptMoveType)]` и `caiMemBuffer[sizeof(CBuilderCAI)]`.

`MoveTypeFactory`/`CUnitLoader` делают placement new этих объектов прямо в буферах юнита. Это уменьшает число аллокаций и улучшает локальность, но увеличивает размер `CUnit`: при добавлении более крупного наследника `AMoveType`/`CCommandAI`/`CUnitScript` сработают `static_assert` в `MoveTypeFactory.cpp:15`/`CUnitLoader.cpp:54` ([Unit.h:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L306), [MoveTypeFactory.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveTypeFactory.cpp#L15), [UnitLoader.cpp:54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L54) — `VERIFIED_SOURCE`).

### 3. Компактные ID-массивы и векторы

`CUnitHandler` хранит два основных массива:

- `std::vector<CUnit*> units` — индекс равен ID;
- `std::vector<CUnit*> activeUnits` — плотный список для обновлений;
- `unitsByDefs` — векторы по командам и определениям.

Итерация по `activeUnits` идёт по плотному массиву указателей, а сами объекты лежат в пуле. Аналогично `CFeatureHandler`/`CProjectileHandler` используют `std::vector`/`std::deque` ([UnitHandler.cpp:172](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L172), [UnitHandler.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L384) — `VERIFIED_SOURCE`).

### 4. Удаление из `activeUnits` — `erase` (сдвиг указателей)

Удаление из `activeUnits` — `erase` (сдвиг указателей), вставка — `push_back`; при массовом удалении порядок и стоимость O(n) отражены в комментариях (`InsertActiveUnit`: закомментированный вариант случайной вставки говорит о trade-off «разбить пиковую нагрузку SlowUpdate vs прыжки по памяти») ([UnitHandler.cpp:184](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L184) — `VERIFIED_SOURCE`).

### 5. Chunking в многопоточных проходах

`for_mt_chunk(b,e,f,minChunkSize,maxChunkSize)` режет диапазон на chunk'и размером `clamp(numElems/numThreads + ..., minChunkSize, maxChunkSize)`.

`CUnitHandler` использует `maxChunkSize=64` для `UpdateState+UpdateWeaponVectors`, чтобы мелкие и крупные юниты распределялись равномернее и не возникало слишком больших последовательных участков ([ThreadPool.h:878](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L878), [UnitHandler.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L416) — `VERIFIED_SOURCE`).

`CUnitScriptEngine::Tick` использует `for_mt(0, animating.size(), ...)` без chunking, затем выполняет последовательный проход по `animating` с `hash_combine` checksum — параллельная и последовательная части разделены.

### 6. Порядок обхода

`UpdateUnits()` выполняет `unit->Update()` последовательно в порядке `activeUnits`, затем параллельную часть и последовательную отправку событий `SendPhysicalStateEvents` в том же порядке. Так одновременно обеспечиваются детерминизм событий и предсказуемый доступ к памяти.

`SlowUpdateUnits()` обновляет порцию юнитов (`activeUnits.size()/15 + 1`) со скользящим курсором. Это «размазывает» нагрузку SlowUpdate по кадрам, но нарушает чисто последовательный доступ к соседним юнитам ([UnitHandler.cpp:339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L339), [UnitHandler.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L384) — `VERIFIED_SOURCE`).

### 7. Освобождение зануляет память

`StaticMemPool::freeMem`/`FixedDynMemPool::freeMem`/`DynMemPool::freeMem` вызывают `std::memset(page, 0, ...)`; это повышает безопасность (нет stale data), но добавляет запись в кэш/память при каждом free. `StaticMemPool::clear()` зануляет весь пул ([MemPoolTypes.h:322](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L322), [MemPoolTypes.h:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L350) — `VERIFIED_SOURCE`).

### 8. Переиспользуемые группы задач

`for_mt` использует recycled task group'ы (`TaskPool` из 256 `shared_ptr` на каждый тип лямбды) — избегает аллокаций на каждый параллельный цикл, но каждая новая лямбда создаёт свой статический пул ([ThreadPool.h:740](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L740) — `VERIFIED_SOURCE`).

## Практические выводы

| Задача | Рекомендация | Осторожность |
|---|---|---|
| Добавление частого объекта симуляции | Рассмотреть существующий пул (`MemPoolTypes.h`) вместо `new`; определить максимальный размер и выравнивание, проверить `static_assert` размера | `StaticMemPool` не проверяет переполнение в release; добавить проверку `can_alloc()`/лимит |
| Изменение `CUnit`/наследников | Помнить, что `CUnit` уже большой из-за inline-буферов; рост `CGroundMoveType`/`CBuilderCAI`/`CLuaUnitScript` требует обновления буферов и пересборки всего | Копирование `CUnit` запрещено/не используется; объекты живут только в пуле |
| Горячий параллельный цикл | Использовать `for_mt_chunk` с разумным `maxChunkSize`, чтобы уменьшить ложное разделение и дисбаланс; писать результаты в отдельный массив и агрегировать детерминированно | Не использовать `std::unordered_map`/`push_back` в параллельной секции; не бросать исключения |
| Много временных контейнеров | `std::vector` с `reserve` (как `unitMemPool.reserve(128)`), избегать частых аллокаций в кадре | Глобальный allocator — mimalloc (кэширует потоки), но аллокации в hot path всё равно дороги |
| Кэш-линии | Проверять размеры часто используемых структур (`sizeof(CUnit)`, `sizeof(CUnit*)` массивы), группировать горячие поля рядом; использовать `alignas` для SIMD/пулов | Не оптимизировать наугад без профилировщика/Tracy; в коде уже есть `TracyPlot`/`ZoneScoped` |
| Измерения | Включать Tracy (`TRACY_ENABLE`) и `RECOIL_DETAILED_TRACY_ZONING` для детальных зон; `TimeProfiler` показывает `Sim::*`, `Draw::*`, `Update::*` | `RECOIL_DETAILED_TRACY_ZONING` сам по себе добавляет накладные расходы (предупреждение в CMake) |

## Типичные ошибки

| Ошибка | Последствия | Как правильно |
|---|---|---|
| Добавить наследника `CUnit`/`AMoveType` больше inline-буфера | Ошибка `static_assert` при сборке или переполнение буфера | Обновите размеры буферов в `Unit.h` и пересоберите |
| Массовое удаление из `activeUnits` в hot path | `erase` сдвигает O(n) указателей | Учитывайте стоимость; батчите удаления, где допустимо |
| Писать в `std::vector`/`unordered_map` из `for_mt` | Гонки/недетерминированный результат | Отдельный массив по индексу + последовательная сборка |
| Ожидать, что `DynMemPool` даст ту же локальность, что `StaticMemPool` | Разные чанки и поиск по карте | Для горячих объектов — `StaticMemPool`/`FixedDynMemPool` |
| Слишком мелкий/крупный chunk в `for_mt_chunk` | Дисбаланс нагрузки или лишние накладные расходы | Подбирайте `min/maxChunkSize` по профилю, как `UnitHandler` (64) |
| Полагаться на `pairs`/порядок `unordered_map` для synced-эффектов | Результат зависит от хеша/планировщика | Сортируйте ключи/храните массивы |

## Ограничения и что не проверено

- В документации нет измерений cache-miss/скорости пулов: `benchmarkMemPoolTypes.cpp`/`benchmarkMimalloc.cpp` существуют, но не запускались при подготовке (`UNVERIFIED` для производительности).
- `StaticMemPool` хранит страницы как `std::array<std::array<uint8_t,S>,N>` — непрерывный блок, но `CUnit`-объекты в нём имеют фиксированный максимальный размер (union), даже если фактический тип меньше (`CUnit` vs `CBuilder`) — это цена отсутствия внешних аллокаций и простая индексация.
- `FixedDynMemPool`/`DynMemPool` разбивают память на чанки/страницы, поэтому локальность между чанками хуже; на ARM64 (где `StaticMemPool` заменён на `FixedDynMemPool`) поведение по памяти отличается от x86_64 — учитывайте это при кросс-платформенных изменениях (`UnitMemPool.h:24`, `FeatureMemPool.h:11`).
- `DynMemPool` использует `spring::unsynced_map<void*, size_t> table` для поиска страницы по указателю — `freeMem` делает хэш-поиск, а не арифметику по индексу; для горячих объектов предпочтительнее `StaticMemPool`/`FixedDynMemPool`.

## Связанные материалы

- [Управление памятью: обзор](index.md)
- [Пулы и аллокаторы](pools-and-allocators.md)
- [Лимиты памяти](limits.md)
- [Многопоточность: планирование задач](../multithreading/task-scheduling.md)
- [Производительность: уровень 5 (C++)](../performance/level5-engine-source.md)
- [Профилирование](../performance/profiling.md)

## Следующий шаг

Изучите жёсткие лимиты и конфигурационные ограничения памяти: [Лимиты памяти](limits.md).

??? info "Источники и проверка достоверности"

    Факты о размещении данных сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`
    (`VERIFIED_SOURCE`); оценки производительности не измерялись (`UNVERIFIED`/`PARTIAL`).

    Исходники: `rts/System/MemPoolTypes.h`, `rts/Sim/Units/Unit.h`, `Unit.cpp`,
    `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Units/UnitMemPool.h`,
    `rts/Sim/MoveTypes/MoveTypeFactory.cpp`, `rts/Sim/Units/UnitLoader.cpp`,
    `rts/Sim/Projectiles/ProjectileHandler.cpp`, `rts/Sim/Units/Scripts/UnitScriptEngine.cpp`,
    `rts/System/Threading/ThreadPool.h`, `rts/System/Misc/TracyDefs.h`.