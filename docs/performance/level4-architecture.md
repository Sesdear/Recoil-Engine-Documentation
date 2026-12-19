# Уровень 4: архитектура игры

Как организовать игровую логику Recoil Engine, чтобы меньше нагружать
симуляцию, Lua, сеть и рендер. Страница не предлагает изменить движок; речь о
паттернах внутри игры (`LuaRules`, `LuaGaia`, `LuaUI`, дефы). Рекомендации
носят характер `PARTIAL` (без измерений); фактические ограничения движка —
`VERIFIED_SOURCE`.

## Разделение synced и unsynced

```mermaid
flowchart LR
    subgraph Synced["Synced (общий детерминированный поток)"]
        R[LuaRules/main.lua<br/>LuaGaia/main.lua]
        RP[(RulesParams)]
        RP --> R
    end
    subgraph Unsynced["Unsynced"]
        RU[LuaRules/draw.lua]
        UI[LuaUI widgets]
        RU --> UI
    end
    R -->|SendToUnsynced / RecvFromSynced| RU
    UI -->|SendLuaRulesMsg / приказы| R
    R -->|Spring.SetGameRulesParam| RP
    RP -->|Spring.GetGameRulesParam| UI
```

- **Synced** (`LuaRules/main.lua`, `LuaGaia/main.lua`): решения, влияющие на
  симуляцию (урон, экономика, ИИ, спавн, приказы). Здесь нельзя использовать
  `io/os/debug` и wall-clock таймеры; см. [level2-lua.md](level2-lua.md).
- **Unsynced** (`LuaRules/draw.lua`, `LuaUI`): визуализация, звук, локальный
  ввод, сбор диагностики. Общение synced → unsynced: `SendToUnsynced` →
  `gadget:RecvFromSynced`; unsynced → synced: `Spring.SendLuaRulesMsg` →
  `gadget:RecvLuaMsg`, `/luarules`, либо приказы
  ([`wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md)).
- **RulesParams** (`Spring.SetGameRulesParam`, `SetTeamRulesParam`,
  `SetUnitRulesParam` и getter'ы `Get*RulesParam`) — стандартный способ публиковать
  gameplay-состояние из synced в UI/unsynced; см.
  [../lua-api/index.md](../lua-api/index.md).
- **`GG`/`WG`** — обычные Lua-таблицы для связи скриптов внутри одного
  окружения; помните, что `GG` synced LuaRules, unsynced LuaRules и synced
  LuaGaia — разные таблицы.

## Централизация и уменьшение избыточной работы

- **Один менеджер вместо N гаджетов на юнита.** Если 100 гаджетов подписываются
  на `UnitCreated`/`GameFrame`, каждый вызов проходит через все обработчики.
  Объединяйте близкую логику или используйте один диспетчер с таблицей
  обработчиков.
- **События вместо polling.** `UnitCreated`/`UnitDestroyed`/`UnitDamaged`
  дешевле, чем перебор всех юнитов каждый кадр. Для периодических задач
  используйте stagger по `frame % N` или очередь с бюджетом на кадр.
- **Бюджетирование.** В synced `GameFrame` обрабатывайте ограниченное число
  элементов очереди за кадр (например, `for i = 1, math.min(#queue, LIMIT)`),
  чтобы не получить всплеск времени кадра. Помните: изменение порядка/темпа
  обработки в synced меняет симуляцию — это допустимо только при осознанном
  изменении правил и одинаково у всех клиентов.
- **Кэширование правил/дефов.** Стройте lookup-таблицы по `UnitDefs`,
  `WeaponDefs`, `FeatureDefs` при `Initialize` (или в `gamedata/*_post.lua`) и
  не обращайтесь к `customParams` в каждом событии.
- **Дедупликация событий.** Несколько юнитов могут одновременно запрашивать
  один и тот же путь/цель/ресурс; объединяйте запросы (например, общий поиск
  цели для группы) и кэшируйте результаты на N кадров.

## Пространственное разбиение в Lua

Движок уже использует `CQuadField` для `Spring.GetUnitsIn*`, но при сложных
правилах (ауры, ремонт, поиск целей, триггеры) полезны собственные структуры:

1. **Сетка (uniform grid).** Делите мир на ячейки фиксированного размера
   (в эльмах), храните `unitID` в бакетах; обновляйте при движении. Отдельного call-in `UnitMoved` в движке нет (есть `UnitMoveFailed`), поэтому индекс обновляется по событиям `UnitCreated`/`UnitDestroyed` и периодически (например, раз в N кадров) по `Spring.GetUnitPosition`. Запрос по области — только соседние ячейки.
2. **Квадродерево/иерархические индексы** — если объекты имеют разный масштаб и
   радиусы; в Lua это дороже по аллокациям, применяйте после профилирования.
3. **Статические индексы** (металспоты, геовенты, стартовые позиции)
   вычисляйте один раз при загрузке карты, а не в каждом callin'е.
4. **Проверяйте границы** и не допускайте дубликатов при добавлении/удалении
   юнитов; очищайте бакеты в `UnitDestroyed`/`Shutdown`.

> Изменения в synced-индексах должны быть детерминированными: не используйте
> итерацию по hash-таблицам (`pairs`) там, где важен порядок применения
> эффектов; сортируйте ключи или храните массивы.

## Паттерны gadget/widget

### Gadget (synced/unsynced)

- Разделяйте файл на synced и unsynced части через `SendToUnsynced ~= nil`
  (как в basecontent `LuaGadgets`) или два файла (`main.lua`/`draw.lua`).
- Используйте `GetInfo()` (standard fields `name`, `desc`, `author`, `date`,
  `license`, `layer`, `enabled`); `layer` управляет порядком загрузки
  ([`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145-L180)).
- Храните настройки в `modoptions` (через `Spring.GetModOptions()`), а не в
  локальных файлах synced-скрипта.
- Не вызывайте `SendToUnsynced` на каждый юнит каждый кадр: пакетируйте
  изменения (например, раз в N кадров или при изменении состояния) и передавайте
  компактные массивы.

### Widget (unsynced UI)

- Избегайте тяжёлой работы в `Update`/`DrawWorld*`; кэшируйте форматированные
  строки, перестраивайте layout только при изменении данных.
- Для массовых элементов (иконки, списки, панели) используйте батчинг Lua
  callouts/`gl` или RmlUi вместо тысяч отдельных вызовов; см.
  [../lua-api/index.md](../lua-api/index.md) и справочник RmlUi.
- Тяжёлые вычисления UI не должны влиять на симуляцию; однако виджеты, которые
  отдают приказы (`Spring.GiveOrderToUnit`), отправляют сетевые команды и
  должны учитывать задержку/синхронизацию (см. примечание `luaui disable` в
  [`test/synctest/README.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md)).

## Батчинг приказов

- Предпочитайте `Spring.GiveOrderToUnitArray`/`Map`/`ArrayToUnitArray` циклам
  с `Spring.GiveOrderToUnit` при массовых приказах (см.
  [level2-lua.md](level2-lua.md)). Ограничение размера пакета — 8192 байта
  (PR 3769); разбивайте большие группы.
- Группируйте юниты по типу/задаче и отдавайте приказ на группу; не
  дублируйте одинаковые приказы каждый кадр.
- Для очередей производства/строительства используйте штатные механизмы
  `CommandAI`/`FactoryCAI` и `AllowCommand`/`CommandFallback`, а не ручное
  управление каждым юнитом через `Spring.SetUnit*`.

## Дизайн больших боёв

1. **Ограничивайте число активных сущностей** на уровне правил игры
   (`maxUnitsPerTeam` через `[MODOPTIONS] MaxUnits`, лимиты юнитов,
   `MAX_UNITS=32000`, `MAX_FEATURES=32000`, `MAX_PROJECTILES=128000`).
2. **Разделяйте частоты:** логика урона/статусов — по событиям; поиск целей —
   не чаще раз в несколько кадров; тяжёлые ауры — по stagger-группам.
3. **Уменьшайте число Lua callin'ов:** если возможно, переносите правила в
   нативные defs/weapon-механизмы, оставляя Lua только уникальную логику.
4. **Следите за памятью:** ограничивайте историю событий, кэши, таблицы
   эффектов; проверяйте `Spring.GetLuaMemUsage()` и `LuaAllocLimit`.
5. **Сетевой трафик:** приказы — основной трафик lockstep; массовые приказы
   могут увеличить пакеты/задержку. Учитывайте `Link*` лимиты и
   `UseNetMessageSmoothingBuffer`.
6. **Рендер:** ограничивайте частицы/декали/эффекты на юнит/взрыв,
   используйте `MaxParticles` и настройки качества; см.
   [level1-content.md](level1-content.md) и [level3-engine-settings.md](level3-engine-settings.md).

## Пример: очередь отложенных действий с бюджетом

```lua
-- Synced gadget: обрабатываем небольшую пачку отложенных задач за кадр.
local queue = {}
local head = 1
local BUDGET = 32

local function schedule(fn, ...)
    local args = { n = select("#", ...), ... }
    queue[#queue + 1] = { fn = fn, args = args }
end

function gadget:GameFrame(frame)
    local processed = 0
    while head <= #queue and processed < BUDGET do
        local job = queue[head]
        head = head + 1
        job.fn(unpack(job.args, 1, job.args.n))
        processed = processed + 1
    end
    if head > 1024 then
        -- периодически подчищаем обработанную часть массива
        local rest = {}
        for i = head, #queue do rest[#rest + 1] = queue[i] end
        queue = rest
        head = 1
    end
end
```

> Этот пример меняет момент выполнения задач относительно «сразу» и потому
> должен одинаково работать у всех клиентов; порядок задач детерминирован
> (FIFO-массив), никаких wall-clock источников нет.

## Типичные ошибки

| Ошибка | Последствия | Как правильно |
|---|---|---|
| Перебирать всех юнитов в `GameFrame`/`Update` | Нагрузка растёт с числом юнитов даже без изменений | События (`UnitCreated`/`UnitDestroyed`/`UnitDamaged`) + периодические порции |
| Менять `pairs`/порядок обхода или частоту в synced-коде без анализа | Другой порядок применения эффектов → desync/изменение реплея | Сортируйте ключи, используйте массивы; изменения — осознанно и одинаково у всех |
| Хранить бесконечные истории/кэши в `GG`/`WG`/глобалах | Рост памяти и деградация GC | Ограничивайте размер, очищайте в `Shutdown`/`UnitDestroyed` |
| Строить lookup по `UnitDefs[id].customParams` в каждом событии | Каждое обращение создаёт таблицу | Стройте кэш один раз при `Initialize` |
| Вызывать `SendToUnsynced` на каждый юнит каждый кадр | Лишние копирования/нагрузка | Пакетируйте изменения (раз в N кадров или при изменении) |
| Дублировать логику в десятках гаджетов на одни события | Каждый call-in проходит через все обработчики | Один диспетчер/менеджер с таблицей обработчиков |
| Думать, что оптимизация Lua не влияет на sync | Изменение частоты/порядка/чисел в synced меняет симуляцию | Проверяйте `synctest` на x86-64/arm64 |

## Ограничения

- Любая оптимизация synced-кода, меняющая порядок/частоту/числа с плавающей
  точкой, может изменить результаты симуляции и вызвать desync; проверяйте на
  всех целевых платформах (x86-64/arm64) и в synctest.
- Архитектурные паттерны не заменяют профилирование: без данных нельзя
  утверждать, что узкое место именно в Lua, а не в pathfinding/рендере
  (`PARTIAL`).

## Связанные материалы

- [level2-lua.md](level2-lua.md), [level5-engine-source.md](level5-engine-source.md)
- [techniques-simd-ecs-dod.md](techniques-simd-ecs-dod.md)
- [../file-formats/vfs.md](../file-formats/vfs.md)
- [../networking/desync.md](../networking/desync.md)
- `../../benchmarks/scenarios/lua-events.md`

## Следующий шаг

Перейдите к архитектуре движка и узким местам C++: [Уровень 5: исходники движка](level5-engine-source.md).

??? info "Источники и проверка достоверности"

    `doc/site/content/docs/guides/wupget.md`, `cont/base/springcontent/LuaGadgets/gadgets.lua`,
    `rts/Lua/LuaHandleSynced.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `test/synctest/README.md`.
    Рекомендации по архитектуре — `PARTIAL` (не измерялись); ограничения движка — `VERIFIED_SOURCE`.
