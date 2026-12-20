# Узкие места: карта диагностики

Страница описывает, **где искать** причины низкой производительности в Recoil Engine 2026.11.11 и какие приборы доступны. Она нужна, когда игра тормозит, но неясно, виноват рендер, симуляция, Lua, сеть или загрузка. Численных порогов и результатов измерений здесь нет: реальные замеры не выполнялись, см. `../../benchmarks/README.md`.

Обозначения: `VERIFIED_SOURCE` — по исходникам pinned commit; `PARTIAL` — диагностическая гипотеза/рекомендация без измерения.

## Слои и общий порядок диагностики

```mermaid
flowchart TB
    A[Симптом: FPS/лаг/фризы] --> B{Есть ли проблема в spring-headless?}
    B -->|да, sim не успевает| S[Simulation CPU]
    B -->|нет, только с рендером| R[Rendering GPU/CPU]
    B -->|не проверялось| C[Сравнить оба режима]
    S --> S1[Pathfinding / QuadField / Weapon / Lua synced]
    R --> R1[Terrain / Water / Shadows / Models / Particles / UI]
    S1 --> T[Profiler: /debug, Tracy, GetProfilerTimeRecord]
    R1 --> T
```

Первый шаг — разделить симуляцию и рендеринг:

1. Запустите сценарий в `spring-headless` (симуляция без графики; виджеты
   работают, но draw-callin'ы ничего не рисуют —
   [`headless-and-dedicated.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md)).
2. Если sim-время велико и без рендера — ищите в CPU-симуляции, pathfinding,
   Lua synced, физике/коллизиях, снарядах, сети/догоне.
3. Если только с окном — смотрите GPU/рендер, UI/widgets, шейдеры, текстуры,
   частицы, траву, воду, тени.
4. Включите встроенный профайлер (`/debug`) и посмотрите `Sim` vs `Draw` и
   дочерние таймеры; при необходимости соберите Tracy-сборку
   ([profiling.md](profiling.md)).

## Симуляция (synced)

### Что делает `SimFrame`

`CGame::SimFrame()` выполняет последовательность:

- Lua GC (`eventHandler.CollectGarbage(false)` при `luaGCControl == 0`) и
  `eventHandler.GameFrame(gs->frameNum)`;
- `helper->Update()`, `readMap->Update()`, `smoothGround.UpdateSmoothMesh()`,
  `mapDamage->Update()`;
- `unitHandler.Update()`, `pathManager->Update()`, `projectileHandler.Update()`,
  `NanoParticles::system.Update()`, `featureHandler.Update()`;
- `unitScriptEngine->Tick(1000 / GAME_SPEED)` и
  `unitHandler.UpdatePostAnimation()`;
- `envResHandler.Update()`, `losHandler->Update()`,
  `CUnitDrawer::UpdateGhostedBuildings()`, `interceptHandler.Update(false)`;
- `teamHandler.GameFrame`, `playerHandler.GameFrame`,
  `eventHandler.GameFramePost`.

Источник: [`Game.cpp:1741-1869`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741-L1869).
Таймеры верхнего уровня: `SCOPED_SPECIAL_TIMER("Sim")`,
`SCOPED_TIMER("Sim::GameFrame")`, `SCOPED_TIMER("Sim::Unit::Update")`,
`SCOPED_TIMER("Sim::Unit::SlowUpdate")`, `SCOPED_TIMER("Sim::Script")`.

### Юниты, движение и коллизии

- `CUnitHandler::UpdateUnits()` обновляет каждый активный юнит; коллизионная
  сетка `moveType->UpdateCollisionMap()` вызывается с частотой
  `(frameNum + unit.id) % modInfo.unitQuadPositionUpdateRate` (по умолчанию
  `3`), а параллельный проход `for_mt_chunk` обновляет physical state и векторы
  оружия ([`UnitHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L390-L456)).
- `SlowUpdate` юнитов стаггерится по 15 кадрам (`UNIT_SLOWUPDATE_RATE`), а
  пересчёт bounding volume вынесен в `for_mt` ([`UnitHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L339-L385)).
- Пространственные запросы идут через `CQuadField` (сетка квадов); размер квада
  задаётся modrule `system.quadFieldQuadSizeInElmos` (по умолчанию 128 эльмов,
  должен быть степенью двойки, диапазон 8–1024)
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L392-L413),
  [`QuadField.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.h)).
- Методы `GroundMoveType` используют `QuadField` для поиска коллизий/avoidance;
  снижение `unitQuadPositionUpdateRate`/`groundUnitCollisionAvoidanceUpdateRate`
  повышает точность, но увеличивает нагрузку (комментарии в
  [`ModInfo.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.h#L49-L55)).

**Как проверить:** `/debug` → таймеры `Sim::Unit::Update`,
`Sim::Unit::SlowUpdate`, `Sim::Unit::UpdateWeaponVectors`,
`ECS::UnitTrapCheckSystem::Update`, `Sim::Path::*`; Tracy-зоны
`Sim::Unit::SlowUpdateST/MT`, `Sim::Unit::UpdateWeaponVectors`. Если узкое место
в Lua-обработчиках, смотрите `Lua::Callins::Synced`.

### Pathfinding

- Два PFS: `HAPFS_TYPE = 0` (legacy, значение по умолчанию `pathFinderSystem =
  HAPFS_TYPE`) и `QTPFS_TYPE = 1` ([`PFSTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/PFSTypes.h),
  [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L125-L141)).
- QTPFS использует EnTT-регистры (`QTPFS::registry`, `externalRegistry`),
  фоновые потоки (`PathingThreadCount`, по умолчанию `0` = число логических
  ядер; `safemodeValue(1)`) и очередь поисковых запросов
  ([`QTPFS/PathManager.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/PathManager.cpp#L63-L70)).
- Настройки QTPFS в `modrules`: `qtMaxNodesSearched` (по умолчанию 8192, минимум
  1024), `qtMaxNodesSearchedRelativeToMapOpenNodes` (0.25),
  `qtRefreshPathMinDist` (512), `pfRepathDelayInFrames` (60, clamp 0–300),
  `pfRepathMaxRateInFrames` (150, clamp 0–3600), `pfRawMoveSpeedThreshold` (0),
  `pfUpdateRateScale` (1.0), `pfRawDistMult` (1.25), `enableSmoothMesh` (true),
  `smoothMeshResDivider` (2, минимум 1), `smoothMeshSmoothRadius` (40, минимум 1)
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L125-L141),
  [`ModInfo.cpp:392-413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L392-L413)).
- Типичные таймеры: `Sim::Path::Requests`, `PathManager::Update`, `ECS::*System::Update`,
  `Sim::Path::*`; таймеры thread-pool — `ThreadPool::RunTask/WaitFor`
  ([`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L119-L127)).

**Как проверить:** сценарий `../../benchmarks/scenarios/mass-pathfinding.md`;
сравнить `modrules.system.pathFinderSystem = 0/1`, `PathingThreadCount`,
`qtMaxNodesSearched`; в Lua-запросах путей (`Spring.RequestPath`) не создавать
лавину запросов каждый кадр.

### Снаряды, оружие, LOS, Features

- `projectileHandler.Update()`, `interceptHandler.Update(false)` входят в
  `SimFrame`; число снарядов ограничено `MAX_PROJECTILES = 128000`
  ([`GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L106-L119)).
- LOS/radar/LOS-мип-уровни задаются modrules `sensors.los.losMipLevel` (1),
  `airMipLevel` (1), `radarMipLevel` (2), `separateJammers` (true), и т.д.;
  проверяются границы уровней
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L360-L386)).
- Таймеры: `Sim::Projectile::*`, `Sim::Los::*` (имена конкретных таймеров
  смотрите через `Spring.GetProfilerRecordNames()` после `/debug`).

### Lua synced

- Синхронизируемый Lua исполняется в `eventHandler.GameFrame()` и других
  synced-callin'ах в общем потоке симуляции; GC вынесен в `CollectGarbage`
  ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1815-L1823),
  [../lua/memory-gc.md](../lua/memory-gc.md)).
- Признаки проблемы: высокие `Lua::Callins::Synced`,
  `Lua::CollectGarbage::Synced`, рост `Spring.GetLuaMemUsage()`, большое время
  `GameFrame`/`UnitCreated`/`UnitDamaged`, множество запросов `Spring.GetUnitsIn*`
  или обход `pairs(UnitDefs)` в горячем пути. См. [level2-lua.md](level2-lua.md).

## Рендеринг (unsynced/GPU)

- Кадр отрисовки: `CGame::Draw()` помечен `SCOPED_SPECIAL_TIMER("Draw")` и
  `Draw` GL debug group; внутри — `DrawGenesis`, terrain/model/particles,
  UI, `gl`-вызовы Lua ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1493-L1530)).
- Подсистемы-кандидаты: террейн (`SMFGroundDrawer`, `ROAM`), вода (`Water`,
  `BumpWater*`), тени (`Shadows`, `ShadowMapSize`), трава (`GrassDetail`),
  модели (`UnitDrawer`, `LuaObjectDrawer`, `S3DModelVAO`), частицы
  (`ProjectileDrawer`, `MaxParticles`, `ProjectileDrawThreadedFill`,
  `ProjectileDrawReuseWaterPasses`), UI (`LuaUI`, `RmlUi`).
- Проверка: `/debug` → `Draw` и дочерние таймеры; Tracy-сборка с GPU-зонами
  (OpenGL timer queries; требуют OpenGL 3.3 или `ARB_timer_query`,
  [`myGL.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GL/myGL.h#L50-L55),
  [`TracyGpu.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Misc/TracyGpu.h)).
  Смена настроек из [level3-engine-settings.md](level3-engine-settings.md) и
  контента из [level1-content.md](level1-content.md).

## Сеть, загрузка и память

### Сеть и темп игры

- Lockstep: по сети передаются приказы, а не состояние; лаг/джиттер влияют на
  скорость догона ([netcode-overview](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)).
- `MinSimDrawBalance` (default 0.15) резервирует долю CPU на отрисовку;
  `MinDrawFPS` (default 2) задерживает sim, чтобы нарисовать минимум кадров;
  `UseNetMessageSmoothingBuffer` (default true) буферизует пакеты с фиксированным
  лагом ([`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L64-L74)).
- Сетевые лимиты: `LinkOutgoingBandwidth` 65536, `LinkIncomingSustainedBandwidth`
  2048, `LinkIncomingPeakBandwidth` 32768, `LinkIncomingMaxPacketRate` 64,
  `LinkIncomingMaxWaitingPackets` 512 ([`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L32-L53)).
- Большинство сетевых/камерных/части UI-настроек теперь применяются на лету
  (live config changes, см. [../configuration/springsettings.md](../configuration/springsettings.md)).

### Загрузка (loading)

- Сканирование архивов и построение VFS происходит при старте/переключении
  мода; `ArchiveCache` (`cache/ArchiveCache22.lua`) ускоряет повторный старт,
  `--calc-checksum` хеширует архив и пишет кэш ([archives.md](../file-formats/archives.md)).
- Модели могут предзагружаться (`PreloadModels`, default 1) и подгружаться в
  `ThreadPool` (`CModelLoader::PreloadModel`); `LoadingMT` — экспериментальная
  загрузка игры в отдельном потоке с предупреждением о глитчах/крашах/дедлоках
  ([`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L217-L243),
  [`LoadScreen.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46)).
- В `infolog.txt` есть таймеры загрузки (например `CArchiveScanner::ScanAllDirs`,
  `Spring.TimeCheck` из `gamedata/defs.lua`) — смотрите `VERIFIED_SOURCE` пути
  [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L447-L457).

### RAM и VRAM

- Аллокатор: `mimalloc` используется по умолчанию (`USE_MIMALLOC=TRUE`), с
  переопределением `operator new/delete` ([`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L672),
  [`MemoryOverride.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemoryOverride.cpp)).
- Память Lua ограничена modrule `system.LuaAllocLimit` (по умолчанию 1536 MiB
  на все состояния) и настраивается пулами (`UseLuaMemPools=true`,
  [../lua/memory-gc.md](../lua/memory-gc.md)).
- Текстурные битмапы используют пул `TextureMemPoolSize` (default 512); в
  Tracy-сборках доступны графики VRAM (`VRAM: textures/buffers/renderbuffers/
  driver used`, см. PR-заметки в
  [`doc/pr-changelogs/3576.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs/3576.md)).

## Сводная таблица «симптом → что проверить»

| Симптом | Вероятные подсистемы | Чем подтвердить |
|---|---|---|
| Низкий FPS, sim не laggy | GPU/рендер, UI, шейдеры, частицы | `/debug`: `Draw` и дочерние; Tracy GPU zones; сравнение с `--safemode`/настройками |
| Низкий FPS и sim lag | Симуляция/Lua/Pathfinding | `spring-headless`; `/debug`: `Sim`; `Lua::Callins::Synced`; `Sim::Path::*` |
| Фризы на несколько кадров | GC, загрузка ресурсов, аллокации, pathfinding burst | `Lua::CollectGarbage::*`, `GetLuaMemUsage`, Tracy, `HangTimeout` stacktrace |
| Растёт RAM | Lua-утечки/кэши, модели, текстуры, архивы | `GetLuaMemUsage`, `[LuaMemPool::LogStats]`, Tracy memory, ASan/Valgrind сборка |
| Растёт VRAM | текстуры/атласы/буферы | Tracy memory plots (`VRAM:*`), размеры текстур/моделей, `MaxTextureAtlasSize*` |
| Лаг в мультиплеере при нормальном CPU/GPU | сеть/буфер/догон | `UseNetMessageSmoothingBuffer`, bandwidth/timeout, `/info`, логи sync |
| Долгая загрузка | архивы/дефы/модели | `LogSections=VFS,ArchiveScanner,Model`; `Spring.TimeCheck` в infolog |

## Ограничения и оговорки

- Раздел не является результатом профилирования конкретных игр; приоритет
  подсистем зависит от карты, игры, числа юнитов и настроек.
- Имена и наличие конкретных `CTimeProfiler` записей зависят от того, какие
  участки кода выполнились и включён ли `/debug`: при выключенном профайлере
  записываются только special timers, поэтому пустой список обычных таймеров —
  ожидаемое поведение.
- Для заголовков `tracy` и GPU-зон требуется сборка с `TRACY_ENABLE=ON`
  ([profiling.md](profiling.md)); без неё макросы Tracy раскрываются в
  no-op ([`TracyDefs.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Misc/TracyDefs.h)).

## Типичные ошибки

| Ошибка | Почему мешает | Как правильно |
|---|---|---|
| Искать причину «тормозов» только в рендере | Симуляция/Lua/Pathfinding могут тормозить и без окна | Сначала сравните сценарий с `spring-headless` |
| Считать `Draw` и `Sim` одним временем | Это разные циклы; балансом управляют `MinDrawFPS`/`MinSimDrawBalance` | Смотрите таймеры отдельно |
| Ожидать пустой список обычных таймеров при выключенном `/debug` | При `!enabled` пишутся только special timers | Включите `/debug` перед чтением `GetProfilerRecordNames` |
| Делать выводы по одному кадру/одному прогону | Пики и шум легко принять за закономерность | Прогрев, несколько прогонов, медиана/разброс |
| Менять настройки и контент одновременно | Неясно, что дало эффект | Меняйте по одной переменной, фиксируйте конфиг |
| Забыть про сеть/догон в мультиплеере | Лаг может быть из-за буфера/очереди, а не CPU | Смотрите `UseNetMessageSmoothingBuffer`, bandwidth/timeout, логи sync |
| Ожидать от `MaxParticles`/`GrassDetail` влияния в headless | Эти настройки влияют только на рендер | Проверяйте на графической сборке |

## Связанные материалы

- [Производительность: методика и инструменты](index.md)
- [Профилирование: Tracy, встроенный профайлер, GDB/perf](profiling.md)
- [Уровень 1: контент](level1-content.md)
- [Уровень 2: Lua](level2-lua.md)
- [Уровень 3: настройки движка](level3-engine-settings.md)
- [Уровень 4: архитектура игры](level4-architecture.md)
- [Уровень 5: исходники движка](level5-engine-source.md)
- [Бенчмарки](../benchmarks/index.md)

## Следующий шаг

Перейдите к профилировщикам и пошаговому рабочему процессу: [Профилирование](profiling.md).

??? info "Источники и проверка достоверности"

    Все ссылки на код ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`);
    диагностические рекомендации и выбор подсистем — `PARTIAL` (не проверялись измерениями).
