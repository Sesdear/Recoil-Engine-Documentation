# Производительность AI

**Статус:** `VERIFIED_SOURCE` для фактов о частоте вызовов, таймерах и синхронности (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`); рекомендации по оптимизации — `DOCUMENTED` (общие практики, не результаты бенчмарков; конкретные цифры не замерялись).

## Что происходит каждый кадр

- Симуляция идёт с частотой `GAME_SPEED = 30` кадров/с (номинал; скорость может регулироваться хостом). `CEngineOutHandler::Update()` вызывается из `CGame::SimFrame` каждый игровой кадр ([`Game.cpp#L1792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1792), `VERIFIED_SOURCE`).
- `CEngineOutHandler::Update()` обходит `activeSkirmishAIs` и для каждого вызывает `CSkirmishAIWrapper::Update(gs->frameNum)` → `handleEvent(EVENT_UPDATE, &SUpdateEvent{frame})` ([`EngineOutHandler.cpp#L128-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128-L131), [`SkirmishAIWrapper.cpp#L406-L409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L406-L409), `VERIFIED_SOURCE`).
- **Lua AI** отдельного вызова `EVENT_UPDATE` не получает (wrapper для LuaAI не создаётся — [`EngineOutHandler.cpp#L533-L536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L533-L536)); её «цикл» — `GameFrame(frame)` в `LuaRules`/гаджетах, который также вызывается каждый симулированный кадр.
- Внешние события (`EVENT_UNIT_CREATED`, `EVENT_UNIT_DESTROYED`, `EVENT_ENEMY_*`, `EVENT_UNIT_DAMAGED`, …) вызываются синхронно в момент события симуляции; `CSkirmishAIWrapper::HandleEvent` вызывает `library->HandleEvent(...)` напрямую ([`SkirmishAIWrapper.cpp#L457-L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L457-L465), `VERIFIED_SOURCE`).
- **Следствие:** любой долгий расчёт в `EVENT_UPDATE`/обработчике события внешнего AI или в `GameFrame` Lua AI напрямую увеличивает время симуляционного кадра. Для внешнего AI это происходит на хосте (клиент игрока/сервер) и задерживает остальных участников; для Lua AI — на **всех** клиентах, т.к. synced-Lua исполняется везде.

## Встроенные таймеры и профилирование

- События внешних AI обёрнуты `AI_SCOPED_TIMER()`: при пустом `activeSkirmishAIs` макрос сразу выходит, иначе создаёт `SCOPED_TIMER("AI")` (группа «AI» в профайлере/Tracy) ([`EngineOutHandler.cpp#L79-L88`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L79-L88), `VERIFIED_SOURCE`).
- Каждый `CSkirmishAIWrapper::HandleEvent` создаёт `ScopedTimer` с индивидуальным именем `AI::{id=<skirmishAIId> team=<teamId> name=<shortName> version=<version>}`; таймер регистрируется в `CTimeProfiler` ([`SkirmishAIWrapper.cpp#L59-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L59-L94), [`SkirmishAIWrapper.cpp#L457-L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L457-L465), `VERIFIED_SOURCE`). Это позволяет увидеть вклад конкретного AI в общий бюджет кадра (в сборках с Tracy/профайлером).
- Для Lua AI профайлер покажет время Lua-вызовов/гаджетов; смотрите [../performance/profiling.md](../performance/profiling.md), [../debugging/profilers.md](../debugging/profilers.md), [../lua/debugging-performance.md](../lua/debugging-performance.md) и [../gadgets/performance.md](../gadgets/performance.md).

## Практические рекомендации: внешний AI

1. **Не делайте тяжёлую работу каждый `EVENT_UPDATE`.** Разделите на:
   - реактивные события (`UNIT_CREATED/FINISHED/DESTROYED`, `ENEMY_ENTER_LOS/RADAR`, `UNIT_DAMAGED`), где вы только обновляете дешёвые структуры;
   - периодическое планирование раз в N кадров (например, `if (evt->frame % 30 == 0)` или реже), где считаете экономику/цели/очереди;
   - редкие тяжёлые задачи (перестройка графа карты, глобальная оценка) — раз в несколько секунд или по событию.
2. **Кэшируйте `UnitDef`.** `getUnitDefs`/`getUnitDefByName` и сотни `UnitDef_*` — вызовы через C ABI; сохраняйте нужные поля (цена, buildTime, скорость, оружие, категории) в своих структурах при старте, а не дергайте их в каждом цикле.
3. **Списки юнитов — инкрементально.** Ведите собственные `std::vector`/`unordered_map` по событиям `UNIT_CREATED/FINISHED/DESTROYED/GIVEN/CAPTURED` и `ENEMY_*`. `getFriendlyUnits`/`getTeamUnits`/`getEnemyUnits` выделяют буферы и фильтруют; вызывайте их только при необходимости (например, при пересчёте угрозы), а не каждый кадр.
4. **Помните о LOS/радаре.** Без читов враги видны только в сенсорах; не пытайтесь «обходить» это, запрашивая все юниты — их просто не будет в списке; стройте разведку сенсорами. Cheat-events/читы увеличивают поток событий и ломают мультиплеер ([skirmish-ai.md](skirmish-ai.md)).
5. **Батчинг приказов.** Групповые команды (`groupId` в `S*UnitCommand`) позволяют одним вызовом отдать приказ группе; но не создавайте группы/пути каждый кадр. Команды, меняющие состояние, проходят через `Engine_handleCommand` и затем через очереди/Lua `Allow*` — это не бесплатно.
6. **Избегайте блокирующего I/O и больших аллокаций в событиях.** Логи (`Log_log`) — короткими порциями, не каждый кадр; файлы сохранения (`EVENT_SAVE`/`LOAD`) — компактные.
7. **`loadSupported=yes`** предпочтительнее, чем `no`: иначе после загрузки сохранения движок досылает события по всем юнитам (`SendUnitEvents`), что добавляет нагрузку и не гарантирует точное восстановление ([`SkirmishAIWrapper.cpp#L108-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L108-L118), [`SkirmishAIWrapper.cpp#L205-L233`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L205-L233), `VERIFIED_SOURCE`).
8. **Не используйте `Engine_executeCommand`/пути без нужды.** Команды `COMMAND_PATH_*` полезны, но каждая инициализация/освобождение пути имеет стоимость; кэшируйте пути/переиспользуйте.
9. **Замеряйте на целевой карте/моде.** Для внешнего AI смотрите профайлер (таймеры `AI` и `AI::{...}`) и логи; для Lua AI — `DebugDrawAI`/профайлеры Lua. Не полагайтесь на «маленькую тестовую карту».

## Практические рекомендации: Lua AI

1. **Троттлинг `GameFrame`.** Проверяйте `frame % N == 0` (например, 30 = 1 с, 15 = 0.5 с). Для тяжёлых задач — 150–300 кадров (5–10 с) или событийный триггер. `GameFrame` вызывается каждый кадр, поэтому пустые ранние возвраты должны быть максимально дешёвыми.
2. **Кэшируйте `UnitDefs`/`UnitDefNames`.** `UnitDefs` — прокси-таблица с метатаблицей, каждое обращение к полю — вызов C; сохраняйте нужные поля в локальную таблицу при первом обращении.
3. **Обновляйте юнитов по событиям.** `UnitCreated`/`UnitFinished`/`UnitDestroyed`/`UnitTaken`/`UnitGiven` дешевле, чем `Spring.GetAllUnits()`/`GetTeamUnits()` каждый цикл. `GetAllUnits()` возвращает таблицу всех активных юнитов и дорог при больших армиях ([`LuaSyncedRead.cpp#L2431-L2470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2431-L2470), `VERIFIED_SOURCE`).
4. **Не вызывайте `GetUnitsInCylinder`/`GetUnitsInRectangle`/`GetUnitsInSphere` каждый кадр.** Это запросы к `QuadField` с созданием таблиц; делайте раз в N кадров и кэшируйте результат до следующего обновления.
5. **`Script.DelayByFrames`** позволяет отложить задачу без `GameFrame`-опроса: `Script.DelayByFrames(delay, func [, args...])`; задержка должна быть положительной, функция хранится по номеру кадра (`gs->GetLuaSimFrame() + delay`) и сериализуется в `.ssf` через `delayedCallsByFrame` ([`LuaHandle.cpp#L4681-L4708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681-L4708), `VERIFIED_SOURCE`). Не создавайте тысячи отложенных замыканий.
6. **Минимизируйте работу в `Allow*` call-in'ах.** `AllowCommand`, `AllowUnitBuildStep`, `AllowUnitCreation`, `AllowUnitCloak` и др. могут вызываться очень часто (каждый шаг стройки/ремонта, каждая команда, каждый `SlowUpdateCloak`); держите в них O(1)-проверки по кэшу/`RulesParam`, а не поиск по карте.
7. **Экономия на `GetTeamResources`.** Функция возвращает 9 значений; берите только нужные: `local m = Spring.GetTeamResources(teamID, "m")` (одно значение) или `local m, cap = ...` ([`LuaSyncedRead.cpp#L1833-L1887`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1887), `VERIFIED_SOURCE`).
8. **Планируйте постройки заранее.** `Spring.TestBuildOrder`/`Pos2BuildPos` — относительно недорогие, но перебор десятков точек на каждого строителя каждый кадр не нужен; кэшируйте свободные места и обновляйте при `UnitCreated/UnitDestroyed`.
9. **Следите за Lua GC и аллокациями.** Не создавайте таблицы в горячих циклах (`GameFrame`, `Allow*`); переиспользуйте таблицы, избегайте `string.format`/конкатенации там, где не нужно. См. [../lua/memory-gc.md](../lua/memory-gc.md), [../lua/debugging-performance.md](../lua/debugging-performance.md).
10. **Не используйте `os.time`/`os.clock` в synced-коде.** Для времени используйте `GameFrame(frame)`, `Spring.GetGameFrame()`; недетерминизм в Lua AI приводит к desync (см. [../networking/desync.md](../networking/desync.md)).
11. **Тяжёлые вычисления — не в `LuaUI`.** LuaUI не синхронизирован и не должен управлять симуляцией; он может только отображать `RulesParam` и слать сообщения/приказы через сеть. Логика AI — в `LuaRules`.

## Как оценить бюджет

- При 30 Гц полный кадр — ~33.3 мс; на симуляцию, сеть, рендер и AI вместе. На практике AI должен оставлять значительный запас, особенно в мультиплеере (лаг хоста задерживает всех).
- В профайлере ищите таймеры `AI` (общий) и `AI::{id=...}` (конкретный внешний AI); для Lua — время гаджетов/Lua-колбэков. Сравнивайте время до/после изменений на репрезентативной сцене (много юнитов, активные бои, загрузка сохранения).
- Не используйте читы/cheat-events как «оптимизацию» — они увеличивают объём событий и могут привести к desync.
- Если AI не успевает, сначала сокращайте частоту планирования и объём запросов к callback/Lua API, затем оптимизируйте структуры данных; перенос вычислений в отдельный поток для внешнего AI возможен только средствами самого AI (callback вызывается в потоке движка, доступ к нему из других потоков не гарантируется и не документирован — `UNVERIFIED`/`PARTIAL`, не полагайтесь на это без отдельной проверки).

## Связанные разделы

- [index.md](index.md), [unit-ai.md](unit-ai.md), [skirmish-ai.md](skirmish-ai.md), [lua-ai.md](lua-ai.md), [cpp-ai.md](cpp-ai.md), [bot-examples.md](bot-examples.md).
- [../performance/index.md](../performance/index.md), [../performance/level2-lua.md](../performance/level2-lua.md), [../performance/profiling.md](../performance/profiling.md).
- [../gadgets/performance.md](../gadgets/performance.md), [../lua/debugging-performance.md](../lua/debugging-performance.md).
- [../debugging/profilers.md](../debugging/profilers.md), [../debugging/desync-debugging.md](../debugging/desync-debugging.md).
