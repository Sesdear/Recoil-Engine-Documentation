# Низкий FPS и лаги

Симптомы: низкая частота кадров, «слайдшоу», рывки, низкая скорость игры
(sim lag). Сначала определите, что именно тормозит: рендер (draw FPS) или
симуляция (sim frame time).

## Быстрая классификация

```mermaid
flowchart TD
    A[Тормозит] --> B[Запустить spring-headless с тем же сценарием]
    B -->|Тормозит и там| C[Симуляция: Lua synced, pathfinding, коллизии, снаряды]
    B -->|Не тормозит| D[Рендер/GPU/UI/окно]
    C --> E[/debug + Tracy + профилировщик]
    D --> E
```

- **Draw FPS** — частота отрисовки; может падать из-за GPU, шейдеров, воды,
  теней, травы, частиц, UI, разрешения.
- **Sim lag** — симуляция не успевает за 30 Гц × speed; причина в CPU:
  pathfinding, коллизии, Lua synced, большое число юнитов/снарядов.
- В `spring-headless` нет рендера — если там тоже медленно, проблема в
  симуляции/Lua, а не в GPU (`VERIFIED_SOURCE`: headless не рендерит).

## Диагностика

1. **Включите профайлер:** `/debug` (или `/debug sort currenttime`), затем
   смотрите overlay `ProfileDrawer` / читайте таймеры из Lua:
   `Spring.GetProfilerRecordNames()`, `Spring.GetProfilerTimeRecord(name)`.
   Ключевые: `Sim`, `Draw`, `Sim::GameFrame`, `Sim::Unit::Update`,
   `Sim::Unit::SlowUpdate`, `Sim::Path::*`, `ECS::*`,
   `Lua::Callins::Synced/Unsynced`, `Lua::CollectGarbage::*`,
   `ThreadPool::*` ([../performance/profiling.md](../performance/profiling.md)).
2. **Tracy-сборка** (`TRACY_ENABLE=ON`) — CPU/GPU зоны; см.
   [../performance/profiling.md](../performance/profiling.md).
3. **Проверьте настройки:**
   - рендер: `Shadows`, `ShadowMapSize`, `Water`, `BumpWater*`,
     `GrassDetail`, `ROAM`, `MSAALevel`, `MaxParticles`,
     `ProjectileDraw*`, `AllowDeferred*`/`AllowCombinedMapRendering`,
     `VSync`, разрешение (`XResolution*`), `ShowFPS`;
   - CPU: `WorkerThreadCount`, `ThreadPinPolicy`, `PathingThreadCount`;
   - баланс sim/draw: `MinDrawFPS`, `MinSimDrawBalance`;
   - Lua: `LuaGarbageCollection*`, `UseLuaMemPools`, `LuaAllocLimit` (modrule);
   - сеть: `UseNetMessageSmoothingBuffer`, `Link*`.
   Полный список — [../configuration/engine-config.md](../configuration/engine-config.md),
   [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md).
4. **Попробуйте `--safemode`:** отключает часть тяжёлых/проблемных настроек
   (safemodeValue); если FPS резко вырос — виновата настройка/GPU-функция.
5. **Проверьте контент и Lua:** число юнитов/снарядов/частиц, сложные
   модели (pieces/вершины), текстуры/атласы, частые Lua-callin'ы и аллокации;
   см. [../performance/level1-content.md](../performance/level1-content.md),
   [../performance/level2-lua.md](../performance/level2-lua.md).
6. **Внешние факторы:** драйвер GPU, фоновые программы, режим питания/троттлинг,
   vsync/частота дисплея (`Spring.GetDisplayTiming()`), окно/фон.

## Что делать по результатам

| Узкое место | Действия (примеры) |
|---|---|
| `Draw`/GPU | Снизить воду/тени/траву/MSAA/разрешение, `MaxParticles`; проверить шейдеры виджетов; `AllowDeferred*`/`AllowCombinedMapRendering` (экспериментально проверять на своей конфигурации) |
| `Sim::Path::*`/`ECS::*` | Тюнинг `gamedata/modrules.lua` (`pathFinderSystem`, `qtMaxNodesSearched`, `pfRepath*`), меньше path-запросов, проверить `PathingThreadCount` |
| `Lua::Callins::Synced`/`Unsynced` | Кэши, события вместо per-frame циклов, батчи приказов, меньше аллокаций; [../performance/level2-lua.md](../performance/level2-lua.md) |
| `Lua::CollectGarbage::*` | Уменьшить мусор таблиц/строк, настроить `LuaGarbageCollectionRunTimeMult`/MemLoadMult, проверить утечки |
| Сеть/догон | Проверить `UseNetMessageSmoothingBuffer`, bandwidth/timeouts, потерю пакетов; см. `../../benchmarks/scenarios/multiplayer.md` |
| Загрузка/фризы | `PreloadModels`, `UseShaderCache`, `VFSCacheArchiveFiles`, `LoadingMT=0` (экспериментальный), меньше моделей/текстур |

> Не меняйте synced-параметры (modrules, частоту обновлений, Lua-порядок) без
> понимания влияния на sync/реплеи; для мультиплеера настройки должны быть
> одинаковыми.

## Ограничения

- Реальные замеры FPS не выполнялись (нет игр/карт) — конкретные цифры и
  «виновник» зависят от вашего сценария (`PARTIAL`).
- Не путайте FPS с sim lag: визуально низкий FPS может быть при нормальной
  симуляции и наоборот (при `MinDrawFPS`/`MinSimDrawBalance`).

## Связанные разделы

- [../performance/index.md](../performance/index.md),
  [../performance/bottlenecks.md](../performance/bottlenecks.md),
  [../performance/profiling.md](../performance/profiling.md)
- [../debugging/profilers.md](../debugging/profilers.md),
  [../debugging/logging.md](../debugging/logging.md)
- [freezes-and-crashes.md](freezes-and-crashes.md)
- `../../benchmarks/README.md`

## Источники

`rts/Game/Game.cpp`, `rts/System/TimeProfiler.*`, `rts/System/GlobalConfig.cpp`,
`inventory/runtime/configs.json`, `doc/site/content/docs/guides/getting-started/headless-and-dedicated.md`.
