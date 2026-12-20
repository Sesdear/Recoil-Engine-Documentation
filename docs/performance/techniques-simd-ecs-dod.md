# SIMD, ECS, DoD, GPU и многопоточность: применимость и риски

Аналитическая страница о том, какие техники оптимизации уже применяются в
Recoil Engine 2026.11.11, какие можно использовать в игре/движке и как каждая
из них влияет на детерминизм и синхронизацию. Все оценки применимости —
`PARTIAL` (не проверялись бенчмарками); факты о коде — `VERIFIED_SOURCE`.

## Сводная таблица

| Техника | Уже в движке? | Где применима | Влияние на детерминизм/sync | Рекомендация |
|---|---|---|---|---|
| SIMD (x86 SSE/AVX, ARM NEON) | Частично: `xsimd` в картах/высотах, ручной SSE в матрицах/SmoothHeightMesh; сборка ограничивает ISA | Рендер, обработка изображений/высот, независимые вычисления | Плавающая точка SIMD может отличаться от скалярной и между архитектурами; `streflop` и `-ffp-contract=off` критичны | В synced-коде только с проверкой битовой эквивалентности (`tools/sync-test`); в unsynced — свободнее |
| ECS (EnTT) | Да, гибридно: QTPFS, движение/события юнитов; `Sim::registry` | QTPFS, move systems, события, новые подсистемы | Итерация компонентов должна быть детерминированной (порядок сущностей/сортировка) | Расширять постепенно, не переписывать всё ядро; следить за `creg`-сериализацией |
| Data-Oriented Design | Частично: массивы, пулы, `std::array`, chunked structures | Горячие циклы юнитов, снарядов, частиц | Требует стабильного порядка обхода в synced-части | Начинать с профилированных горячих циклов |
| GPU Compute/offload | Для симуляции нет; рендер использует OpenGL | Визуальные эффекты, постобработка, вычисления для UI | **Не переносить synced-симуляцию на GPU**: драйверы/GPU дают разные результаты, нет гарантии детерминизма, задержка readback | Только unsynced/визуальные задачи |
| Многопоточность | `ThreadPool`, `for_mt`/`for_mt_chunk`, QTPFS-потоки, загрузка моделей, threaded fill частиц | Независимые задачи, рендер, загрузка, QTPFS | Гонки и недетерминированный порядок ломают sync; внешние запросы QTPFS уже пришлось staging-ить (2026.09) | В synced — только там, где результат детерминирован; новые запросы — через sync-safe точку |
| Async/фоновые задачи | Загрузка (`LoadingMT` — экспериментально), `PreloadModels`, аудио, сеть | I/O, подготовка ассетов, сеть | Не изменять synced-состояние из фоновых потоков; только подготовка данных и staging | Предпочитать `ThreadPool`/`PreloadModels`, избегать `LoadingMT` в продакшене |
| Иерархический pathfinding | QTPFS (квадродерево, sharing), HAPFS | QTPFS-режим, тюнинг `qt*` modrules | Изменение pathfinding меняет маршруты и симуляцию; должно быть одинаковым у всех | Использовать QTPFS где проверено; профилировать `PathManager`/`ECS::*` |
| Пространственный индекс | `CQuadField` (равномерная сетка), Lua-кэши | Ding/foreign запросы, Lua-логика | В synced-коде детерминированный порядок выборки | Использовать `Spring.GetUnitsIn*`/QuadField, для Lua — собственная сетка |
| Частота обновлений | `SlowUpdate` 15 кадров, `unitQuadPositionUpdateRate`, `groundUnitCollisionAvoidanceUpdateRate`, QTPFS update scale, `NanoParticles*SampleRate` | Симуляция/Lua/визуал | Изменение частоты в synced меняет результат и реплеи; в unsynced — безопасно | Тюнить осознанно; фиксировать в `modrules`/конфиге |

## SIMD

**Что есть (`VERIFIED_SOURCE`):**

- `xsimd` в `ReadMap.cpp`, `SMFReadMap.cpp`, `ROAM/Patch.cpp` — редукции/максимумы
  высот ([`ReadMap.cpp:596`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L596),
  [`SMFReadMap.cpp:491`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L491)).
- Ручные `__m128` в `Matrix44f.cpp`, `SmoothHeightMesh.cpp`, `FastMath.h`;
  `simd_compat.h` подключает `sse2neon` на ARM64.
- Сборочные флаги: `-mno-sse3... -mno-avx -mno-avx2 -mno-fma` в fallback-режиме,
  `-mfpmath=sse`; на ARM64 `sse2neon` с закомментированными `SSE2NEON_PRECISE_*`
  («will cause desyncs!»)
  ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L451-L520)).
- `streflop` включён по умолчанию и обязателен для мультиплеера
  ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L439-L444)).
- Внешние библиотеки: `xxhash` (SIMD-ускорение хешей), `simdjson`.

**Где применять:** визуальные вычисления (частицы, нормали, шейдерные
препроцессинги, обработка картинок), операции с высотами/сплатами, фильтрация
больших массивов вне synced-потока. В synced-симуляции — только если
результат битово совпадает со скалярным на всех целевых платформах (x86-64,
arm64); иначе desync между клиентами. Для проверки используйте
[`tools/sync-test`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/sync-test)
и `test/synctest` ([`test/synctest/README.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md)).

## ECS / EnTT

- Движок уже использует `entt::registry` для QTPFS и части движения/событий
  ([level5-engine-source.md](level5-engine-source.md#ecs--entt-что-реально-используется)).
- ECS хорошо подходит для новых независимых подсистем с массовыми сущностями
  (снаряды, эффекты, юниты), но требует:
  - детерминированного порядка обхода (например, сортировка по entity/unit ID
    или хранение стабильного списка) для synced-логики;
  - интеграции с `creg`-сериализацией сохранений;
  - обновления Lua-биндингов и `SaveLoadUtils` при новых компонентах.
- Полная миграция `CUnit`/`CWeapon` на ECS — крупный рефакторинг с риском для
  sync и совместимости; без измерений и отдельного плана не рекомендуется
  (`PARTIAL`).

## Data-Oriented Design

- В движке уже есть компактные структуры и пулы: `StaticMemPool`,
  `FixedDynMemPool`, `ChunkedArray`, `CompactVector`, `FreeListMap`,
  фиксированные `std::array` под лимиты `MAX_UNITS`, `MAX_FEATURES`,
  `MAX_PROJECTILES`.
- DoD-подход в игре: хранить данные в плоских Lua-массивах (SoA вместо таблиц
  объектов) для массовых вычислений, кэшировать defs, избегать создания таблиц
  в hot path. В C++ — выносить горячие поля в плоские массивы и обрабатывать
  их пакетами (`for_mt_chunk` уже применяется в `UnitHandler::UpdateUnits`).
- Ограничение: изменения структуры данных симуляции должны быть
  сериализуемыми (`creg`) и сохранять порядок обхода; профилируйте до и после.

## GPU Compute/offload

- Движок рендерит через OpenGL; для симуляции GPU-вычисления не используются.
- **Не переносите детерминированную симуляцию на GPU** без отдельного
  исследования: результаты float-операций зависят от GPU/драйвера, порядок
  выполнения и readback-задержки могут различаться между машинами; lockstep
  требует побитовой идентичности. Это архитектурный риск (`PARTIAL`,
  `UNSUPPORTED` для текущего движка).
- Безопасные направления: визуальные эффекты (частицы, шейдерная анимация,
  постобработка), вычисления для LuaUI/инструментов, где результат не влияет
  на симуляцию. В 2026.09 добавлены нативные GL4 nano-частицы
  (`NanoParticlesGL4`, default false — [`NanoParticleConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/NanoParticles/NanoParticleConfig.cpp#L13)).

## Многопоточность и async

- `ThreadPool` (`WorkerThreadCount`, `ThreadPinPolicy`, `SetCoreAffinity`)
  используется для `for_mt`, загрузки моделей, рендера частиц, обновления
  физических векторов и QTPFS.
- В synced-коде многопоточность допустима только при детерминированном
  результате: например, параллельное вычисление независимых значений с записью
  в массив по индексу и последующей последовательной обработкой (как в
  `UnitHandler::UpdateUnits`). Общие структуры данных и Lua-состояние из
  воркеров не обновляются.
- QTPFS-пример важности staging: внешние запросы пути из Lua/юнитов/AI
  помещаются во внешний реестр и переносятся во внутренний в sync-safe точке,
  чтобы фоновые потоки не увидели создание сущностей; это исправление 2026.09
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L154-L158)).
- `LoadingMT` (default 0) помечен в исходнике как экспериментальный с
  «visual glitches, crashes and deadlocks»
  ([`LoadScreen.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46)).
- Асинхронная загрузка ассетов (`PreloadModels` + `ThreadPool`) безопасна для
  загрузки; для игровой логики synced используйте только детерминированные
  события.

## Иерархический pathfinding и пространственный индекс

- QTPFS — уже реализованный иерархический pathfinding с квадродеревом и
  разделяемыми сегментами путей; HAPFS — legacy-сетка. Выбор и параметры — в
  `modrules.system` (`pathFinderSystem`, `qtMaxNodesSearched`,
  `qtRefreshPathMinDist`, `pfRepath*`).
- `CQuadField` — равномерная сетка для пространственных запросов; размер квада
  `quadFieldQuadSizeInElmos` (default 128, степень двойки). Увеличение квада
  уменьшает число квадов, но увеличивает число кандидатов в каждом запросе;
  выбор зависит от плотности юнитов (`PARTIAL`, требуется измерение).
- В Lua пространственные структуры стоит строить только для логики, которую
  нельзя выразить штатными `Spring.GetUnitsIn*`/`GetUnitNearestEnemy`, и
  обновлять их событиями, а не полным пересчётом каждый кадр.

## Частота обновлений

| Механизм | Значение/источник | Что меняет |
|---|---|---|
| `SlowUpdate` юнитов | `UNIT_SLOWUPDATE_RATE = 15` кадров ([`GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L57)) | Реже — дешевле, но меняет поведение и sync |
| Позиция в QuadField | `movement.unitQuadPositionUpdateRate = 3` (clamp 1–15) | Точность коллизий vs CPU |
| Collision avoidance | `movement.groundUnitCollisionAvoidanceUpdateRate = 3` (clamp 1–15) | Реакция на препятствия vs CPU |
| QTPFS update | `system.pfUpdateRateScale = 1.0`, `pfRepathDelayInFrames = 60`, `pfRepathMaxRateInFrames = 150` | Частота перестроений/обновлений путей |
| LOS/radar mip | `sensors.los.losMipLevel=1`, `airMipLevel=1`, `radarMipLevel=2` | Разрешение/стоимость сенсоров |
| Nano particles LuaUI | `NanoParticlesUpdateLuaUISampleRate = 0.25` (0–1) | Частота батчевых событий в LuaUI ([`NanoParticleConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/NanoParticles/NanoParticleConfig.cpp#L46-L51)) |

Любое изменение synced-частоты должно быть одинаковым у всех участников и
проверяться на воспроизводимость; для визуальных/UI-параметров (unsynced)
такого ограничения нет.

## Рекомендуемый порядок внедрения

1. Измерить базовый сценарий (`benchmarks/runner` / `/debug` / Tracy).
2. Оптимизировать контент и настройки (уровни 1 и 3).
3. Оптимизировать Lua (уровень 2) и архитектуру игры (уровень 4).
4. Только затем рассматривать изменения C++: DoD/ECS в профилированных горячих
   циклах, многопоточность с детерминированным результатом, SIMD с
   тестированием на x86-64/arm64.
5. GPU offload — только для несвязанных с симуляцией задач.

## Типичные ошибки

| Ошибка | Почему рискованно | Как правильно |
|---|---|---|
| Включать SIMD/AVX/FMA в synced-коде «для скорости» | Другой порядок округления/результат между x86-64 и ARM64 → desync | Только после проверки битовой эквивалентности (`tools/sync-test`, `test/synctest`) |
| Переносить симуляцию на GPU | Результаты GPU/драйверов и readback не гарантируют побитовую идентичность | GPU — только для unsynced/визуальных задач |
| Переписывать всё ядро на ECS | Крупный рефакторинг с риском для `creg`-сериализации и sync | Расширять EnTT постепенно, начиная с профилированных подсистем |
| Обновлять synced-структуры из фоновых потоков | Гонки и недетерминированный порядок | Staging в sync-safe точке, как в QTPFS (2026.09) |
| Менять частоты/`modrules` только у части игроков | Разная симуляция и расхождение checksum | Одинаковые настройки у всех, проверка на обеих архитектурах |
| Полагаться на `LoadingMT` как на стабильный путь | Экспериментально, возможны glitch/crash/deadlock | Используйте `PreloadModels`/`ThreadPool` для ассетов |

## Ограничения

- Ни одна из идей не проверена бенчмарками в рамках подготовки документации
  (`PARTIAL`); реальный выигрыш зависит от сценария.
- Любые изменения, влияющие на synced-порядок/float, могут вызвать desync;
  см. [../networking/desync.md](../networking/desync.md).

## Связанные материалы

- [level5-engine-source.md](level5-engine-source.md), [level4-architecture.md](level4-architecture.md)
- [../configuration/modrules.md](../configuration/modrules.md)
- [profiling.md](profiling.md)
- [../debugging/desync-debugging.md](../debugging/desync-debugging.md)

## Следующий шаг

Вернитесь к методике измерений и проверьте выбранную технику на своём сценарии: [Производительность: методика](index.md) и [Бенчмарки](../benchmarks/index.md).

??? info "Источники и проверка достоверности"

    `CMakeLists.txt`, `rts/System/Threading/ThreadPool.cpp`, `rts/Sim/Ecs/*`,
    `rts/Sim/Path/QTPFS/*`, `rts/System/Sync/SyncChecker.cpp`,
    `rts/Map/ReadMap.cpp`, `rts/Map/SMF/SMFReadMap.cpp`, `rts/System/Misc/TracyGpu.h`,
    `doc/site/content/changelogs/changelog-2026-09.markdown`, `tools/sync-test/`.
    Факты о коде — `VERIFIED_SOURCE`; оценки применимости — `PARTIAL` (не проверялись бенчмарками).
