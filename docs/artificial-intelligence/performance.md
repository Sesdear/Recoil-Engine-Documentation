# Производительность AI

Страница объясняет, как измерять и оптимизировать нагрузку от AI в Recoil Engine `2026.11.11`: с какой частотой вызываются внешние AI и Lua AI, какие таймеры и профилировщики доступны, как правильно троттлить `GameFrame`, кэшировать данные и избегать тяжёлых вызовов callback в горячих путях. Практические рекомендации идут первыми, внутренние детали таймеров и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для фактов о частоте вызовов, таймерах и синхронности (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`); рекомендации по оптимизации — `DOCUMENTED` (общие практики, не результаты бенчмарков; конкретные цифры не замерялись).

## Что происходит каждый кадр

- Симуляция идёт с частотой `GAME_SPEED = 30` кадров/с (номинал; скорость может регулироваться хостом). `CEngineOutHandler::Update()` вызывается из `CGame::SimFrame` каждый игровой кадр ([`Game.cpp#L1792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1792), `VERIFIED_SOURCE`).
- `CEngineOutHandler::Update()` обходит `activeSkirmishAIs` и для каждого вызывает `CSkirmishAIWrapper::Update(gs->frameNum)` → `handleEvent(EVENT_UPDATE, &SUpdateEvent{frame})` ([`EngineOutHandler.cpp#L128-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128-L131), [`SkirmishAIWrapper.cpp#L406-L409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L406-L409), `VERIFIED_SOURCE`).
- **Lua AI** отдельного вызова `EVENT_UPDATE` не получает (wrapper для LuaAI не создаётся — [`EngineOutHandler.cpp#L533-L536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L533-L536)); её «цикл» — `GameFrame(frame)` в `LuaRules`/гаджетах, который также вызывается каждый симулированный кадр.
- Внешние события (`EVENT_UNIT_CREATED`, `EVENT_UNIT_DESTROYED`, `EVENT_ENEMY_*`, `EVENT_UNIT_DAMAGED`, …) вызываются синхронно в момент события симуляции; `CSkirmishAIWrapper::HandleEvent` вызывает `library->HandleEvent(...)` напрямую ([`SkirmishAIWrapper.cpp#L457-L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L457-L465), `VERIFIED_SOURCE`).
- **Следствие:** любой долгий расчёт в `EVENT_UPDATE`/обработчике события внешнего AI или в `GameFrame` Lua AI напрямую увеличивает время симуляционного кадра. Для внешнего AI это происходит на хосте (клиент игрока/сервер) и задерживает остальных участников; для Lua AI — на **всех** клиентах, т.к. synced-Lua исполняется везде.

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

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `GAME_SPEED` / `Game.gameSpeed` | int | `30` | Номинальная частота симуляции (кадров/с) | `if frame % Game.gameSpeed == 0 then ... end` |
| `EVENT_UPDATE.frame` | int | — | Номер кадра у внешнего AI | `if ((evt->frame % 30) == 0)` |
| `GameFrame(frame)` интервал | int | — | Троттлинг Lua AI; 30 — 1 с, 15 — 0.5 с, 150–300 — 5–10 с | `if frame % 150 ~= 0 then return end` |
| `Script.DelayByFrames(delay, fn)` | int, function | — | Отложенный вызов; `delay > 0` | `Script.DelayByFrames(30, fn)` |
| `loadSupported` (`AIInfo.lua`) | string | — | `'yes'`/`'no'`; влияет на досыл событий при загрузке | `'yes'` |
| `groupId` в `S*UnitCommand` | int | — | Групповой приказ; `-1` для одиночного | `cmd.groupId = -1` |
| `AllowWeaponTarget` частота | call-in | — | Вызывается при каждом переборе целей (при watch-регистрации) | держите проверку дешёвой |
| `AllowUnitBuildStep` частота | call-in | — | Каждый шаг каждого строителя | O(1)-проверка |

## Проверка в игре

1. Запустите матч с большим числом юнитов/активным боем (или загрузкой сохранения) и откройте профайлер/логи; сравните время симуляции/таймеры `AI`/`AI::{...}` до и после изменений.
2. Для внешнего AI проверьте, что `handleEvent(EVENT_UPDATE)` не делает тяжёлых расчётов каждый кадр (добавьте счётчик/лог времени выполнения на репрезентативном матче).
3. Для Lua AI проверьте `GameFrame`-троттлинг и отсутствие тяжёлых вызовов в `Allow*`; при необходимости используйте `DebugDrawAI`/профайлеры Lua ([../debugging/profilers.md](../debugging/profilers.md)).
4. Проверьте, что `GetEnemyUnits`/события врагов не пытаются обходить LOS без необходимости и что читы отключены в мультиплеере.
5. При сохранении/загрузке `.ssf` сравните нагрузку с `loadSupported=yes` и `no` на вашем AI.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Лаги симуляции в мультиплеере при работе Lua AI | Synced Lua AI выполняется на всех клиентах; тяжёлый `GameFrame`/`Allow*` | Троттлите `GameFrame`, вынесите тяжёлое в редкие задачи, кэшируйте данные; проверьте профайлером |
| Лаги у хоста при внешнем AI | Долгий `EVENT_UPDATE`/обработчик события блокирует симуляцию хоста | Планируйте раз в N кадров, кэшируйте `UnitDef`/списки, не блокируйте поток |
| Много времени в `Allow*` колбэках | Поиск по карте/тяжёлые расчёты в `AllowCommand`/`AllowUnitBuildStep`/`AllowUnitCloak` | Держите O(1)-проверки по кэшу/`RulesParam` |
| Постоянные вызовы `GetUnitsInCylinder`/`GetAllUnits` | Запросы каждый кадр создают таблицы и обходят `QuadField` | Кэшируйте результаты/списки, обновляйте по событиям и раз в N кадров |
| Спам логов в `infolog.txt` | `Log_log`/`Spring.Echo` каждый кадр | Логируйте коротко и редко (по событиям/раз в секунду) |
| `loadSupported=no` даёт всплеск событий после загрузки | Движок досылает события юнитов (`SendUnitEvents`) | Реализуйте `EVENT_SAVE`/`EVENT_LOAD` и `loadSupported=yes` |
| Читы включены «для скорости/полной карты» | Cheat-events увеличивают поток событий и ломают мультиплеер | Не используйте читы; стройте разведку сенсорами |
| `Script.DelayByFrames` с нулевой задержкой/тысячами замыканий | Функция требует положительную задержку; замыкания сериализуются и накапливаются | Проверяйте `delay > 0`, ограничивайте число отложенных вызовов |
| Недетерминированный Lua AI приводит к desync | Использование `os.time`/`os.clock`, unsynced-данных, разного порядка вызовов | Используйте `GameFrame`/`GetGameFrame()`, детерминированные операции; в synced Lua `math.random` подменяется на `gsRNG` |
| Потоковая оптимизация внешнего AI ломает callback | Callback вызывается в потоке движка; доступ из других потоков не гарантируется | Не обращайтесь к callback из других потоков без проверки; оптимизируйте алгоритмы/частоту |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Таймеры и профилирование.** События внешних AI обёрнуты `AI_SCOPED_TIMER()`: при пустом `activeSkirmishAIs` макрос сразу выходит, иначе создаёт `SCOPED_TIMER("AI")` (группа «AI» в профайлере/Tracy) ([`EngineOutHandler.cpp#L79-L88`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L79-L88), `VERIFIED_SOURCE`). Каждый `CSkirmishAIWrapper::HandleEvent` создаёт `ScopedTimer` с индивидуальным именем `AI::{id=<skirmishAIId> team=<teamId> name=<shortName> version=<version>}`; таймер регистрируется в `CTimeProfiler` ([`SkirmishAIWrapper.cpp#L59-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L59-L94), [`SkirmishAIWrapper.cpp#L457-L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L457-L465), `VERIFIED_SOURCE`). Это позволяет увидеть вклад конкретного AI в общий бюджет кадра (в сборках с Tracy/профайлером). Для Lua AI профайлер покажет время Lua-вызовов/гаджетов; смотрите [../performance/profiling.md](../performance/profiling.md), [../debugging/profilers.md](../debugging/profilers.md), [../lua/debugging-performance.md](../lua/debugging-performance.md) и [../gadgets/performance.md](../gadgets/performance.md).

    **Потоки и синхронность.** `CEngineOutHandler::Update()` вызывается из `CGame::SimFrame` каждый кадр; `CSkirmishAIWrapper::HandleEvent` напрямую вызывает `library->HandleEvent`; callback и команды синхронны относительно симуляции. Перенос вычислений в отдельный поток возможен только средствами самого AI, но доступ к callback из других потоков не документирован и не гарантируется (`UNVERIFIED`/`PARTIAL`).

??? info "Источники и проверка достоверности"

    - Частота вызовов и синхронность: [`Game.cpp#L1792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1792), [`EngineOutHandler.cpp#L79-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L79-L131), [`EngineOutHandler.cpp#L523-L537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L537), [`SkirmishAIWrapper.cpp#L108-L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L108-L465).
    - Таймеры/профилирование: [`EngineOutHandler.cpp#L79-L88`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L79-L88), [`SkirmishAIWrapper.cpp#L59-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L59-L94).
    - Lua-производительность: [`LuaHandle.cpp#L4681-L4708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681-L4708), [`LuaSyncedRead.cpp#L1833-L1887`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1887), [`LuaSyncedRead.cpp#L2431-L2470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2431-L2470).
    - `VERIFIED_SOURCE`: частота вызовов, таймеры и синхронность подтверждены по pinned-исходникам; `DOCUMENTED`: рекомендации — общие практики без замеров; `UNVERIFIED`/`PARTIAL`: многопоточность внешнего AI и доступ к callback из других потоков не проверялись.

## Связанные материалы

- [index.md](index.md), [unit-ai.md](unit-ai.md), [skirmish-ai.md](skirmish-ai.md), [lua-ai.md](lua-ai.md), [cpp-ai.md](cpp-ai.md), [bot-examples.md](bot-examples.md).
- [../tutorials/08-ai-opponent.md](../tutorials/08-ai-opponent.md), [../projects/23-simple-game-ai.md](../projects/23-simple-game-ai.md).
- [../performance/index.md](../performance/index.md), [../performance/level2-lua.md](../performance/level2-lua.md), [../performance/profiling.md](../performance/profiling.md).
- [../gadgets/performance.md](../gadgets/performance.md), [../lua/debugging-performance.md](../lua/debugging-performance.md).
- [../debugging/profilers.md](../debugging/profilers.md), [../debugging/desync-debugging.md](../debugging/desync-debugging.md).

## Следующий шаг

[Вернуться к обзору раздела «Искусственный интеллект» →](index.md)
