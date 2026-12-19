# Производительность и оптимизация

Назначение раздела — дать практическую методику измерения и поиска узких мест
Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) без выдуманных чисел и
неподтверждённых обещаний. Все ссылки на исходники ведут на pinned commit.

> **Статус измерений.** На момент подготовки раздела реальные замеры FPS,
> времени кадра или бенчмарки на движке **не выполнялись**: в окружении есть
> только официальный бинарник 2026.11.11 без игровых архивов и карт. Ни одна
> цифра производительности ниже не является результатом измерения; числовые
> значения — это константы и значения по умолчанию из исходников.

## Обозначения статусов

| Статус | Значение |
|---|---|
| `VERIFIED_SOURCE` | Подтверждено по исходникам pinned commit. |
| `VERIFIED_RUNTIME` | Подтверждено запуском официального бинарника 2026.11.11. |
| `VERIFIED_TEST` | Подтверждено тестом движка. |
| `DOCUMENTED` | Взято из документации репозитория движка. |
| `PARTIAL` | Вывод или рекомендация с явной оговоркой; не измерялось. |
| `EXPERIMENTAL` | Помечено в исходниках/документации как экспериментальное. |
| `DEPRECATED` / `REMOVED` / `UNSUPPORTED` | Устарело, удалено или не поддерживается. |

## Модель времени: sim frame и draw frame

В Recoil симуляция дискретна и синхронизируема (lockstep), а рендеринг идёт
отдельным циклом с интерполяцией.

```mermaid
flowchart LR
    D[Draw frame: UpdateUnsynced / Draw] -->|"по времени"| U{Наступил новый SimFrame?}
    U -->|да| S[SimFrame: gs->frameNum += 1, 30 Гц при speed=1]
    U -->|нет| D
    S --> R[unitHandler.Update, pathManager, projectiles, LOS, Lua GameFrame...]
    R --> D
```

- `GAME_SPEED = 30`: частота симуляционных кадров (sim frames) в секунду при
  игровой скорости 1× ([`GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L43-L50)). `Game.gameSpeed` в Lua равен этому значению ([`LuaConstGame.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L44-L45)).
- `SimFrame()` увеличивает `gs->frameNum`, замеряет `Sim`-таймер и вызывает
  `unitHandler.Update()`, `pathManager->Update()`, `projectileHandler.Update()`,
  `losHandler->Update()`, `unitScriptEngine->Tick()` и `eventHandler.GameFrame()`
  ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741-L1869)).
- `SlowUpdate` юнитов выполняется раз в `UNIT_SLOWUPDATE_RATE = 15` кадров
  (около 2 Гц), команды — раз в `TEAM_SLOWUPDATE_RATE = 30` кадров
  ([`GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L65)).
- Draw frame (`UpdateUnsynced` → `Draw`) выполняется с частотой, зависящей от
  vsync, предела кадра и нагрузки; при отставании симуляции движок может
  пропускать/задерживать отрисовку (`MinDrawFPS`, `MinSimDrawBalance`)
  ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235-L1500)).
- `Spring.GetGameFrame()` / `gadget:GameFrame(frame)` считают **sim frames**;
  `gadget:Update(dt)`/`widget:Update(dt)` вызываются на **draw frame** и получают
  `dt` в секундах ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L913-L925), [`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2620-L2635)).
- Поэтому «низкий FPS» и «медленная симуляция» — разные диагнозы. В
  `headless`-сборке рендеринга нет: измеряется только симуляция и Lua-логика
  ([руководство по headless/dedicated](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md)).

## Что доступно в движке для измерений

| Инструмент | Контекст | Что даёт | Источник |
|---|---|---|---|
| `Spring.GetTimer()`, `Spring.GetTimerMicros()` | unsynced Lua | Метка времени (lightuserdata) с ms/µs разрешением; сравнивать через `Spring.DiffTimers` | [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L779-L903) |
| `Spring.GetFrameTimer`, `Spring.GetLastSwapBuffersEnd`, `Spring.GetDisplayTiming` | unsynced Lua | Время начала кадра, окончание swap, период дисплея и фактический swap interval | [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L805-L873) |
| `Spring.GetProfilerRecordNames()`, `Spring.GetProfilerTimeRecord(name, frameData?)` | unsynced Lua | Список таймеров `CTimeProfiler` и запись `total/current/max_dt/time_pct/peak_pct` | [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L612-L666) |
| `/debug`, `/debug sort ...`, `/debug reset` | Чат/консоль | Включает debug-отрисовку и overlay `ProfileDrawer`, меняет сортировку таймеров | [`UnsyncedGameCommands.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1488-L1592) |
| `CTimeProfiler` (встроенный) | C++ | Специальные таймеры `Sim`, `Draw`, `Lua::Callins::Synced`, `Lua::Callins::Unsynced`, `Lua::CollectGarbage::Synced`, `Lua::CollectGarbage::Unsynced`; обычные `SCOPED_TIMER` учитываются только при включённом профайлере | [`TimeProfiler.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.h#L20-L230), [`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L119-L390) |
| Tracy | Сборка с `TRACY_ENABLE=ON` | CPU-зоны, GPU-зоны (OpenGL timer queries), графики, сообщения лога, память/VRAM (в Tracy-сборках с поддержкой GPU) | [`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L182-L201), [`TracyGpu.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Misc/TracyGpu.h) |
| `tracy` в Lua + `tracy.LuaTracyPlot*` | Lua | Зоны из Lua (`tracy.ZoneBegin/ZoneEnd`) и пользовательские графики (`LuaTracyPlot`) в Tracy-сборке | [`TracyLua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L178-L184), [`LuaTracyExtra.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp) |
| `Spring.GetLuaMemUsage()` | unsynced Lua | Суммарные аллокации Lua по handle/global | [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L674-L722) |
| `/DumpState` | Unsynced-команда (требует cheat/сервер) | Дамп хешей/полей состояния по диапазону кадров — прежде всего для desync, не для FPS | [`UnsyncedGameCommands.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L3717-L3735), [`DumpState.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/DumpState.cpp#L200) |
| `tools/benchmark/` | Shell + demo | Устаревший набор для `--benchmark`/`--benchmarkstart`; в `--help` 2026.11.11 таких флагов нет — **не запускался и несовместим как есть** | [`tools/benchmark`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/benchmark), `inventory/runtime/help.txt` (`../../inventory/runtime/help.txt`) |
| `benchmarks/runner` | Шаблоны | Вспомогательный gadget/скрипт для воспроизводимых сценариев; **не проверялся на реальной игре/карте** | `../../benchmarks/README.md` |

## Методика измерения

1. **Зафиксируйте версию и окружение.** Сохраните вывод `spring --sync-version`
   (или `spring --version`), коммит, тип сборки (Release/Tracy/Debug), ОС,
   CPU/GPU/VRAM/RAM, версию драйвера, разрешение, частоту дисплея, настройки
   питания и профиль охлаждения.
2. **Изолируйте данные.** Используйте `--isolation --isolation-dir <dir>` и
   `--write-dir <out>` (см. [справочник по springsettings](../configuration/springsettings.md)),
   чтобы исключить влияние посторонних архивов и сохранить `infolog.txt` и
   результаты в отдельный каталог.
3. **Зафиксируйте сценарий.** Один и тот же start script, карта, игровой архив,
   `[MODOPTIONS]`, `FixedRNGSeed` и `GameID`; для мультиплеера — одинаковые
   архивы и `--sync-version`.
4. **Отделите прогрев от измерения.** Дайте игре загрузиться, прогрузить
   модели/шейдеры и выйти на установившийся режим; фиксируйте окно измерения в
   sim frames (`Spring.GetGameFrame()`) или по таймеру.
5. **Измеряйте независимые величины.** Отдельно: sim frame time (CPU-симуляция),
   draw frame time/FPS (GPU+рендер), Lua-время и память, сеть, загрузка
   (loading time), RAM/VRAM. Не смешивайте FPS с «скоростью игры»: при
   `MinDrawFPS`/`MinSimDrawBalance` движок может притормаживать sim, чтобы
   отрисовать кадры ([`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L70-L74)).
6. **Повторяйте и сохраняйте сырые данные.** Минимум 3–5 прогонов на конфигурацию,
   сохраняйте `infolog.txt`, CSV/JSON замеров, профиль Tracy при необходимости;
   в отчёте указывайте медиану и разброс, а не только лучшее значение.
   Шаблон — `../../benchmarks/RESULTS_TEMPLATE.md`.

> Для воспроизводимых прогонов используйте `FixedRNGSeed` в `[GAME]` start
> script: он инициализирует синхронизируемый RNG конкретным seed (0 — случайный)
> ([`start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md#L59), [`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L622-L631)).

## Как выбирать инструмент

```mermaid
flowchart TD
    A[Жалоба: тормозит] --> B{Headless тоже тормозит?}
    B -->|да| C[Сима/Pathfinding/Lua synced]
    B -->|нет| D[Рендер/GPU/UI unsynced]
    B -->|нет данных| E[Снять оба режима]
    C --> F[/debug → Sim, Sim::GameFrame, SlowUpdate, Path, Lua::Callins::Synced/]
    D --> G[/debug → Draw, Lua::Callins::Unsynced, Tracy GPU zones/]
    F --> H[Tracy / GDB / perf / GetProfilerTimeRecord]
    G --> H
```

## Типичные ошибки измерений

- Замер FPS без фиксации разрешения, vsync, частоты дисплея и фоновых
  приложений.
- Измерение на карте/архиве, отличающихся от эталонных, либо на разных
  `modrules`/`modoptions`.
- Профилирование Tracy с `TRACY_ON_DEMAND` без понимания, что события до
  подключения клиента не попадут в трассу (это документировано как смысл
  опции; см. [`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L187-L190)).
- Включение `DEBUG`/`LoadingMT` и сравнение с релизной сборкой как будто это
  одна и та же конфигурация.
- Ожидание, что обычные `SCOPED_TIMER` пишутся в `CTimeProfiler` при выключенном
  профайлере: при `!enabled` сохраняются только special timers
  ([`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L364-L383)).

## Подразделы

- [bottlenecks.md](bottlenecks.md) — где искать узкие места по подсистемам.
- [level1-content.md](level1-content.md) — контент: модели, текстуры, звук, дефы.
- [level2-lua.md](level2-lua.md) — оптимизация Lua без нарушения синхронизации.
- [level3-engine-settings.md](level3-engine-settings.md) — настройки движка и
  modrules, влияющие на производительность.
- [level4-architecture.md](level4-architecture.md) — архитектура игровой логики.
- [level5-engine-source.md](level5-engine-source.md) — архитектурные узкие места C++.
- [techniques-simd-ecs-dod.md](techniques-simd-ecs-dod.md) — SIMD/ECS/DoD/GPU/MT
  и последствия для детерминизма.
- [profiling.md](profiling.md) — Tracy, встроенный профайлер, GDB/perf.

## Источники и статус проверки

- Исходники Recoil Engine на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`
  (`rts/Game/Game.cpp`, `rts/System/TimeProfiler.*`, `rts/Lua/LuaUnsyncedRead.cpp`,
  `rts/System/Misc/TracyDefs.h`, `rts/System/Misc/TracyGpu.h`).
- Снимки runtime-метаданных: `inventory/runtime/help.txt` (`../../inventory/runtime/help.txt`),
  `inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`).
- `VERIFIED_SOURCE` — архитектура времени, профайлеры, API таймеров; реальные
  измерения производительности отсутствуют (`PARTIAL` для всех рекомендаций по
  оптимизации).
