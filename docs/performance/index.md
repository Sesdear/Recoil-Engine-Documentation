# Производительность: как измерять и оптимизировать

Сначала измерьте, что тормозит: симуляция или графика. Возьмите одну карту и одинаковый набор объектов, затем сравните обычный клиент и headless. Меняйте по одному условию, иначе не узнаете, какая правка помогла.

Назначение раздела — дать практическую методику измерения и поиска узких мест Recoil Engine **2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) без выдуманных чисел и неподтверждённых обещаний. Сначала вы поймёте, чем отличаются кадр симуляции и кадр отрисовки, затем научитесь измерять их доступными инструментами и пройдёте пять уровней оптимизации — от контента до C++. Все ссылки на исходники ведут на pinned-коммит.

> **Статус измерений.** На момент подготовки раздела реальные замеры FPS, времени кадра или бенчмарки на движке **не выполнялись**: в окружении есть только официальный бинарник 2026.11.11 без игровых архивов и карт. Ни одна цифра производительности ниже не является результатом измерения; числовые значения — это константы и значения по умолчанию из исходников.

## Что это такое

У Recoil Engine два независимых ритма:

- **sim frame** (кадр симуляции) — шаг детерминированного мира: движение, оружие, снаряды, Lua-правила. При игровой скорости 1× он идёт с частотой `GAME_SPEED = 30` кадров в секунду.
- **draw frame** (кадр отрисовки) — обновление unsynced-состояния, UI и рендеринг. Его частота зависит от vsync, предела кадра и нагрузки.

«Низкий FPS» и «медленная симуляция» — разные диагнозы. Симуляция может успевать, а тормозить будет рендер; и наоборот, при медленной симуляции движок способен притормаживать отрисовку или саму симуляцию, чтобы сохранить баланс.

## Зачем это нужно

Вы добавили в мод сотни юнитов и видите, что игра «тормозит». Прежде чем что-то менять, нужно ответить на вопросы:

1. Тормозит симуляция или рендер? Проверьте сценарий в `spring-headless` (без графики) и в обычной сборке.
2. Что именно занимает время: Lua-гаджеты, pathfinding, физика, частицы, текстуры?
3. Изменилась ли ситуация после правки? Для этого нужно измерить один и тот же сценарий с одинаковыми настройками до и после.

Без измерений легко «оптимизировать» не то место и получить регрессию.

## Как это работает: модель времени

В Recoil симуляция дискретна и синхронизируема (lockstep), а рендеринг идёт отдельным циклом с интерполяцией.

```mermaid
flowchart LR
    D[Draw frame: UpdateUnsynced / Draw] -->|"по времени"| U{Наступил новый SimFrame?}
    U -->|да| S[SimFrame: gs->frameNum += 1, 30 Гц при speed=1]
    U -->|нет| D
    S --> R[unitHandler.Update, pathManager, projectiles, LOS, Lua GameFrame...]
    R --> D
```

- `GAME_SPEED = 30`: частота симуляционных кадров (sim frames) в секунду при игровой скорости 1× ([`GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L43-L50)). `Game.gameSpeed` в Lua равен этому значению ([`LuaConstGame.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L44-L45)).
- `SimFrame()` увеличивает `gs->frameNum`, замеряет `Sim`-таймер и вызывает `unitHandler.Update()`, `pathManager->Update()`, `projectileHandler.Update()`, `losHandler->Update()`, `unitScriptEngine->Tick()` и `eventHandler.GameFrame()` ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741-L1869)).
- `SlowUpdate` юнитов выполняется раз в `UNIT_SLOWUPDATE_RATE = 15` кадров (около 2 Гц), команды — раз в `TEAM_SLOWUPDATE_RATE = 30` кадров ([`GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L65)).
- Draw frame (`UpdateUnsynced` → `Draw`) выполняется с частотой, зависящей от vsync, предела кадра и нагрузки; при отставании симуляции движок может пропускать/задерживать отрисовку (`MinDrawFPS`, `MinSimDrawBalance`) ([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1235-L1500)).
- `Spring.GetGameFrame()` / `gadget:GameFrame(frame)` считают **sim frames**; `gadget:Update(dt)`/`widget:Update(dt)` вызываются на **draw frame** и получают `dt` в секундах ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L913-L925), [`LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2620-L2635)).
- Поэтому «низкий FPS» и «медленная симуляция» — разные диагнозы. В `headless`-сборке рендеринга нет: измеряется только симуляция и Lua-логика ([руководство по headless/dedicated](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md)).

## Практический пример измерения

Простой замер участка Lua-кода выполняется в **unsynced**-контексте (например, в виджете LuaUI или `LuaRules/draw.lua`) через `Spring.GetTimerMicros()` и `Spring.DiffTimers()`. В synced-коде эти функции недоступны — там время измеряют через встроенный профайлер (`/debug`) или Tracy.

```lua
-- Unsynced widget или LuaRules/draw.lua: замер блока кода
local function measure(fn, iterations)
    local start = Spring.GetTimerMicros()
    for i = 1, iterations do
        fn(i)
    end
    -- DiffTimers(endTimer, startTimer, returnMs, fromMicroSecs)
    local elapsedMs = Spring.DiffTimers(Spring.GetTimerMicros(), start, true, true)
    return elapsedMs / iterations
end

local function work()
    -- тестируемый участок: например, чтение позиций юнитов
    local _ = Spring.GetUnitPosition(1)
end

Spring.Echo(string.format("[bench] 1000 calls: %.4f ms/call", measure(work, 1000)))
```

Чтобы увидеть, какие таймеры движок ведёт сам, включите `/debug` и прочитайте записи профайлера:

```lua
-- Unsynced: список таймеров и их статистика
local names = Spring.GetProfilerRecordNames()
for _, name in ipairs(names) do
    local total, current, maxDt, pct, peak = Spring.GetProfilerTimeRecord(name)
    if total > 0 then
        Spring.Echo(string.format("%-32s total=%.2fms cur=%.2fms max=%.2fms %.1f%%",
            name, total, current, maxDt, pct * 100))
    end
end
```

- `Spring.GetTimerMicros()` возвращает метку времени с микросекундным разрешением; `Spring.DiffTimers(t2, t1, true, true)` возвращает разницу в миллисекундах. Оба доступны только в unsynced-контексте (`LuaUnsyncedRead.cpp`).
- `Spring.GetProfilerTimeRecord(name)` возвращает `total`, `current`, `max_dt`, `time_pct`, `peak_pct`; при `frameData=true` шестым значением добавляется таблица из 128 кадров. `Spring.GetProfilerRecordNames()` даёт имена таймеров.
- Таймеры `Sim`, `Draw`, `Lua::Callins::Synced`, `Lua::Callins::Unsynced`, `Lua::CollectGarbage::Synced`, `Lua::CollectGarbage::Unsynced` пишутся как special timers даже при выключенном обычном профайлере; обычные `SCOPED_TIMER` учитываются только при включённом профайлере (после `/debug`).
- Для точного разбора CPU/GPU и памяти используйте Tracy-сборку и внешние инструменты — см. [profiling.md](profiling.md).

## Методика измерения

1. **Зафиксируйте версию и окружение.** Сохраните вывод `spring --sync-version` (или `spring --version`), коммит, тип сборки (Release/Tracy/Debug), ОС, CPU/GPU/VRAM/RAM, версию драйвера, разрешение, частоту дисплея, настройки питания и профиль охлаждения.
2. **Изолируйте данные.** Используйте `--isolation --isolation-dir <dir>` и `--write-dir <out>` (см. [справочник по springsettings](../configuration/springsettings.md)), чтобы исключить влияние посторонних архивов и сохранить `infolog.txt` и результаты в отдельный каталог.
3. **Зафиксируйте сценарий.** Один и тот же start script, карта, игровой архив, `[MODOPTIONS]`, `FixedRNGSeed` и `GameID`; для мультиплеера — одинаковые архивы и `--sync-version`.
4. **Отделите прогрев от измерения.** Дайте игре загрузиться, прогрузить модели/шейдеры и выйти на установившийся режим; фиксируйте окно измерения в sim frames (`Spring.GetGameFrame()`) или по таймеру.
5. **Измеряйте независимые величины.** Отдельно: sim frame time (CPU-симуляция), draw frame time/FPS (GPU+рендер), Lua-время и память, сеть, загрузка (loading time), RAM/VRAM. Не смешивайте FPS с «скоростью игры»: при `MinDrawFPS`/`MinSimDrawBalance` движок может притормаживать sim, чтобы отрисовать кадры ([`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L70-L74)).
6. **Повторяйте и сохраняйте сырые данные.** Минимум 3–5 прогонов на конфигурацию, сохраняйте `infolog.txt`, CSV/JSON замеров, профиль Tracy при необходимости; в отчёте указывайте медиану и разброс, а не только лучшее значение. Шаблон — `../../benchmarks/RESULTS_TEMPLATE.md`.

> Для воспроизводимых прогонов используйте `FixedRNGSeed` в `[GAME]` start script: он инициализирует синхронизируемый RNG конкретным seed (0 — случайный) ([`start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md#L59), [`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L622-L631)).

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

## Уровни оптимизации (1–5)

Начинайте с первых уровней: они дешевле и безопаснее для детерминизма.

| Уровень | Страница | О чём |
|---|---|---|
| Диагностика | [bottlenecks.md](bottlenecks.md) | где искать узкие места по подсистемам и чем подтвердить |
| 1. Контент | [level1-content.md](level1-content.md) | модели, текстуры, звук, дефы, карты |
| 2. Lua | [level2-lua.md](level2-lua.md) | оптимизация Lua без нарушения синхронизации |
| 3. Настройки движка | [level3-engine-settings.md](level3-engine-settings.md) | `springsettings.cfg`, `modrules`, влияющие на производительность |
| 4. Архитектура игры | [level4-architecture.md](level4-architecture.md) | организация логики Lua, события, кэши, бюджетирование |
| 5. Исходники движка | [level5-engine-source.md](level5-engine-source.md) | архитектурные узкие места C++ и что реально используется |
| Техники | [techniques-simd-ecs-dod.md](techniques-simd-ecs-dod.md) | SIMD/ECS/DoD/GPU/MT и последствия для детерминизма |
| Профилирование | [profiling.md](profiling.md) | Tracy, встроенный профайлер, GDB/perf |

## Типичные ошибки измерений

- Замер FPS без фиксации разрешения, vsync, частоты дисплея и фоновых приложений.
- Измерение на карте/архиве, отличающихся от эталонных, либо на разных `modrules`/`modoptions`.
- Профилирование Tracy с `TRACY_ON_DEMAND` без понимания, что события до подключения клиента не попадут в трассу (это документировано как смысл опции; см. [`rts/lib/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L187-L190)).
- Включение `DEBUG`/`LoadingMT` и сравнение с релизной сборкой как будто это одна и та же конфигурация.
- Ожидание, что обычные `SCOPED_TIMER` пишутся в `CTimeProfiler` при выключенном профайлере: при `!enabled` сохраняются только special timers ([`TimeProfiler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/TimeProfiler.cpp#L364-L383)).
- Замер одного прогона без прогрева и без повторений: результат может быть шумом, а не эффектом правки.
- Замер Lua-таймерами из synced-кода: `Spring.GetTimerMicros`/`DiffTimers` там недоступны, а попытка «измерить» таким способом меняет поведение мода.

??? info "Источники и проверка достоверности"

    - Исходники Recoil Engine на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`
      (`rts/Game/Game.cpp`, `rts/System/TimeProfiler.*`, `rts/Lua/LuaUnsyncedRead.cpp`,
      `rts/System/Misc/TracyDefs.h`, `rts/System/Misc/TracyGpu.h`).
    - Снимки runtime-метаданных: `inventory/runtime/help.txt` (`../../inventory/runtime/help.txt`),
      `inventory/runtime/configs.json` (`../../inventory/runtime/configs.json`).
    - `VERIFIED_SOURCE` — архитектура времени, профайлеры, API таймеров; реальные
      измерения производительности отсутствуют (`PARTIAL` для всех рекомендаций по
      оптимизации).

    Статусы: `VERIFIED_SOURCE` — подтверждено по исходникам pinned commit; `VERIFIED_RUNTIME` — подтверждено запуском
    официального бинарника 2026.11.11; `VERIFIED_TEST` — подтверждено тестом движка; `DOCUMENTED` — взято из
    документации репозитория движка; `PARTIAL` — вывод или рекомендация с явной оговоркой (не измерялось);
    `EXPERIMENTAL` — помечено в исходниках/документации как экспериментальное; `DEPRECATED`/`REMOVED`/`UNSUPPORTED` —
    устарело, удалено или не поддерживается.

## Связанные материалы

- [Бенчмарки и шаблоны результатов](../benchmarks/index.md)
- [Карта узких мест](bottlenecks.md)
- [Профилирование: Tracy, встроенный профайлер, GDB/perf](profiling.md)
- [Уровень 2: оптимизация Lua](level2-lua.md)
- [Уровень 3: настройки движка](../performance/level3-engine-settings.md)
- [Конфигурация движка](../configuration/engine-config.md)
- [Управление памятью](../memory-management/index.md)
- [Детерминизм и desync](../networking/desync.md)

## Следующий шаг

Перейдите к готовым сценариям, шаблону протокола и правилам воспроизводимых прогонов: [Бенчмарки](../benchmarks/index.md).

<div class="lesson-nav" markdown>

[← Управление памятью](../memory-management/index.md){ .md-button }

[Далее: Бенчмарки →](../benchmarks/index.md){ .md-button .md-button--primary .lesson-next }

</div>
