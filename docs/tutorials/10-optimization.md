---
hide:
  - footer
---

# Урок 10. Оптимизация

**Результат:** вы научитесь измерять нагрузку Lua-кода в Recoil и снижать её в synced-логике, HUD, виджетах и RmlUi: замеры, троттлинг, кэширование, ранние выходы и профилирование.

Продолжайте после [уроков 06–08](08-ai-opponent.md). Полезные справочники: [Производительность виджетов](../widgets/performance.md), [Производительность гаджетов](../gadgets/performance.md), [Обзор производительности](../performance/index.md).

??? info "Источники и проверка достоверности"

    **Статус:** рекомендации основаны на исходниках (`LuaHandle.cpp`, `widgets.lua`, `LuaOpenGL.cpp`, `RmlUi_Backend.cpp`); численных замеров не проводилось (`PARTIAL`/`UNVERIFIED` для производительности).

## Что это такое

**Оптимизация** — это уменьшение времени и ресурсов, которые тратит код игры или интерфейса, без изменения игровых правил. В Recoil нужно отдельно смотреть на две части:

- **Synced-логика** (`LuaRules`) должна быть быстрой и детерминированной, поскольку выполняется на каждом клиенте и влияет на синхронизацию.
- **Unsynced-код** (`LuaUI`, RmlUi, отрисовка) влияет на FPS конкретного игрока и не должен выполнять тяжёлую работу в каждом кадре.

## Зачем это нужно

При росте числа юнитов, виджетов и UI-элементов Lua-скрипты могут стать узким местом: падает FPS, увеличивается время симуляции, появляются лаги при движении мыши или отрисовке HUD. Оптимизация помогает:

- не тормозить на больших RTS-баталиях;
- уменьшить копирование таблиц и лишние вызовы `Spring.*`;
- сохранить детерминизм synced-логики;
- быстрее находить причину просадки измерением, а не догадками.

## Как это работает

1. **Сначала измерьте:** зафиксируйте FPS, время кадра или время выполнения участка кода. Без замеров легко оптимизировать не то место.
2. **Найдите горячий путь:** `GameFrame`/`Update`/`DrawScreen` или конкретный виджет/гаджет.
3. **Уберите лишнюю работу:** троттлинг по кадрам, кэширование результатов API, ранний выход при скрытом UI, переиспользование шрифтов и буферов.
4. **Проверьте синхронизацию:** изменения в synced-коде дополнительно тестируйте в мультиплеере (урок 09).
5. **Сравните результат:** включите и отключите виджет, сравните FPS и `infolog.txt`.

## Практическая реализация

1. Добавьте временный замер в `Update` (код из [«Примера кода»](#пример-кода)) или используйте `Spring.GetTimer`/`Spring.DiffTimers`.
2. Отключайте подозрительные виджеты командой `/luaui disablewidget<Name>` и гаджеты через `DisableGadget` из полного `gadgetHandler` (у `/luarules` в базовом менеджере без `handler=true` нет per-gadget disable).
3. Для synced-гаджетов проверьте, что тяжёлые операции выполняются не каждый кадр, а по таймеру `frame % N == 0`.
4. Для LuaUI-виджетов вынесите обновление данных в `Update`/события, а в `DrawScreen` оставьте только отрисовку и ранний выход `if Spring.IsGUIHidden() then return end`.
5. Для RmlUi обновляйте только изменившиеся поля data model и не пересоздавайте стили/контексты в цикле.
6. Проверьте синтаксис и запустите матч с включённым/выключенным виджетом, сравните FPS (`Spring.GetFPS()`) и `infolog.txt` на ошибки.
7. При изменении synced-кода проверьте мультиплеер (урок 09) и [диагностику desync](../cookbook/diagnose-desync.md).

## Пример кода

### 1. Замер времени в `Update`

```lua
local timer = Spring.GetTimer()
local frames = 0

function widget:Update()
    frames = frames + 1
    if frames >= 120 then
        local elapsed = Spring.DiffTimers(Spring.GetTimer(), timer)
        Spring.Echo(string.format("[perf] 120 updates in %.4fs (%.3f ms/frame)",
            elapsed, elapsed * 1000 / 120))
        timer = Spring.GetTimer()
        frames = 0
    end
end
```

Не оставляйте такой замер в релизе: он пишет в лог каждые 120 обновлений. Используйте его, чтобы понять, сколько времени занимает участок кода, и сравнить варианты до/после.

### 2. Сравнение HUD «до/после»

Неоптимально:

```lua
function widget:DrawScreen()
    local team = Spring.GetMyTeamID()
    local metal = Spring.GetTeamResources(team, "metal") -- каждый кадр + новая таблица selected
    local selected = Spring.GetSelectedUnits()
    for _, unitID in ipairs(selected) do
        local ud = UnitDefs[Spring.GetUnitDefID(unitID)]
        -- поиск текстуры/шрифта/строки каждый кадр
    end
end
```

Оптимальнее:

```lua
function widget:Update()
    -- обновляем данные раз в кадр, но без лишних таблиц в DrawScreen
    local team = Spring.GetMyTeamID()
    widget.metal, widget.mMax = Spring.GetTeamResources(team, "metal")
    widget.selectedCount = Spring.GetSelectedUnitsCount()
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then return end
    local vsx, vsy = Spring.GetViewGeometry()
    gl.Color(1, 1, 1, 1)
    gl.Text(string.format("M %.0f/%.0f  sel %d",
        widget.metal or 0, widget.mMax or 0, widget.selectedCount or 0),
        20, vsy - 30, 14, "v")
end
```

В неоптимальном варианте `DrawScreen` запрашивает ресурсы и выделение на каждой отрисовке. В оптимальном данные обновляются в `Update` (раз за draw-кадр), а `DrawScreen` только рисует строку и сразу выходит при скрытом интерфейсе.

### 3. Synced-гаджеты

| Приём | Что делать | Источник |
|---|---|---|
| Троттлинг `GameFrame` | Выполнять периодическую логику не каждый кадр, а `frame % N == 0` (но состояние должно оставаться детерминированным) | [`LuaHandle.cpp` L869](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869) |
| Кэш полей `UnitDefs` | `UnitDefs[id]` — прокси с `__index`; предвычисляйте нужные поля в таблицу `[unitDefID]` | [`LuaUnitDefs.cpp` L100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L100) |
| Локализация API | Кэшируйте `local spCreateUnit = Spring.CreateUnit` и т. п. | стандартная практика Lua; примеры движка: [`unit_script.lua` L120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L120) |
| Избегать `SendToUnsynced` каждый кадр | Передавайте дельты/только при изменениях; копирование таблиц дорогое | [`LuaHandleSynced.cpp` L2022](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022) |
| Не использовать `SYNCED` в цикле | Каждое чтение создаёт копию | [`LuaSyncedTable.cpp` L86](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L86) |
| Осторожно с `Tick`-логикой | Тяжёлые операции разбивайте на кадры/очереди | — |

### 4. LuaUI-виджеты

- **`Update(dt)` vs `GameFrame`**: `Update` вызывается каждый draw-frame (при высоком FPS чаще 30 раз/с), `GameFrame` — каждый sim-кадр ([`main.lua` L70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70), [`widgets.lua` L1107](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1107)). Тяжёлые вычисления в `Update` снижают FPS; для логики, привязанной к симуляции, используйте `GameFrame`, для плавной анимации — `Update` с дешёвой интерполяцией.
- **Кэшируйте результаты `Spring.*`**: `GetSelectedUnits`, `GetTeamResources`, `GetAllUnits` возвращают новые таблицы; обновляйте их раз в кадр или по событию.
- **`IsAbove`** вызывается при каждом движении мыши/`Update`; держите проверку дешёвой, возвращайте `false` сразу при промахе.
- **Display lists/VBO/VAO** для статической геометрии; пересоздавайте по `ViewResize`/`FontsChanged`, удаляйте в `Shutdown` ([`LuaOpenGL.cpp` L6660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6660)).
- **Шрифты** загружайте один раз; используйте `font:Begin()/End()` для пакетной отрисовки текста ([`LuaFonts.cpp` L399](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L399)).
- **`DrawScreen` вызывается для всех виджетов**; ранний `return` при `Spring.IsGUIHidden()` или отсутствии данных экономит вызовы GL.
- **Safe-wrap**: при `SAFEWRAP=1` каждый call-in обёрнут в `pcall`; для горячих виджетов это добавляет накладные расходы, но `unsafe=true` отключает защиту от ошибок ([`widgets.lua` L686](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686)).

### 5. RmlUi

- **Обновляйте только изменившиеся поля** data model; присваивание `dm.x = ...` вызывает `DirtyVariable` ([`DataModel.cpp` L55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55)).
- **Вложенные таблицы:** `local t = dm:__GetTable()`, измените, затем один `dm:__SetDirty("topKey")`; не вызывайте `DirtyVariable` на каждый элемент массива.
- **Не обновляйте модель, если документ скрыт** (`document:Hide()`), и возобновляйте обновление при показе.
- **Стили:** не вызывайте `ReloadStyleSheet()` в цикле; держите статические стили в `.rcss`/`<style>`, меняйте классы (`SetClass`) вместо перегенерации DOM.
- **RmlUi обновляет/рендерит все контексты** в `RmlGui::Update`/`RenderFrame`; не создавайте контекст на каждый виджет без необходимости, используйте общий контекст (как в шаблоне `hud.rml`).
- **Ограничения:** `document:Show()/Hide()` и `RemoveDataModel` при `Shutdown` обязательны для предотвращения утечек ([`../user-interface/examples/rml-hud/widget.lua`](../user-interface/examples/rml-hud/widget.lua)).

## Описание параметров

| Параметр / API | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `Spring.GetTimer()` | function | — | Получить текущее время для замера | `local timer = Spring.GetTimer()` |
| `Spring.DiffTimers(t2, t1)` | function | — | Разница времени в секундах | `local elapsed = Spring.DiffTimers(Spring.GetTimer(), timer)` |
| `Spring.GetGameFrame()` | function | — | Номер симуляционного кадра | `if frame % N == 0 then ... end` |
| `Spring.GetFPS()` | function | — | Текущий FPS для сравнения до/после | `Spring.GetFPS()` |
| `Spring.GetDrawSeconds()` | function | — | Время отрисовки кадра | `Spring.GetDrawSeconds()` |
| `Spring.GetDisplayTiming()` | function | — | Тайминги отображения | `Spring.GetDisplayTiming()` |
| `frames` | number | `0` в примере | Накопитель обновлений до вывода замера | `if frames >= 120 then ... end` |
| `SAFEWRAP` / `unsafe` | настройка виджета | — | Включает/отключает защитную обёртку call-in'ов | `unsafe = true` отключает `pcall` (осторожно) |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Оптимизация ничего не дала | изменения сделаны без измерений или не в горячем пути | сначала замерьте `Update`/`DrawScreen` и сравните FPS до/после |
| Ошибка при обращении к юниту | кэшированный `UnitID` переиспользован после смерти юнита | проверяйте `Spring.ValidUnitID` перед использованием ID |
| Desync после оптимизации | `os.clock`/`os.time` в synced или изменение порядка обхода таблиц | используйте synced-API и детерминированный порядок; проверьте урок 09 |
| Игра падает или ведёт себя нестабильно после отключения защиты | `SAFEWRAP=0`/`unsafe=true` без обработки ошибок | не отключайте `SAFEWRAP` без понимания последствий; ошибка в call-in может уронить/рассинхронизировать игру |
| Утечки памяти при перезагрузке | забыты `gl.DeleteList`/`gl.DeleteFont`/`doc:Close`/`RemoveDataModel` | освобождайте ресурсы в `Shutdown` и проверяйте перезагрузку `/luaui reload` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - Lua-таймеры и профилирование: [`LuaUnsyncedRead.cpp` L784](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L784), [L884](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L884), [L3813](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3813) — `GetTimer`, `DiffTimers`, `GetFPS`, `GetDrawSeconds`, `GetDisplayTiming`.
    - `LuaHandle.cpp` — троттлинг `GameFrame` (`L869`); `LuaUnitDefs.cpp` L100 — прокси `UnitDefs`; `unit_script.lua` L120 — локализация API.
    - `LuaHandleSynced.cpp` L2022 — стоимость `SendToUnsynced`; `LuaSyncedTable.cpp` L86 — копирование при чтении `SYNCED`.
    - `cont/LuaUI/main.lua` L70 и `widgets.lua` L1107 — `Update` vs `GameFrame`; `LuaOpenGL.cpp` L6660 — display lists/VBO/VAO; `LuaFonts.cpp` L399 — шрифты; `widgets.lua` L686 — safe-wrap.
    - `DataModel.cpp` L55 — `DirtyVariable`; `RmlUi_Backend.cpp` — обновление/рендер RmlUi-контекстов.
    - Tracy-профилирование и встроенные `SCOPED_TIMER`-секции движка — см. [../performance/index.md](../performance/index.md).

??? info "Источники и проверка достоверности"
    - Рекомендации основаны на исходниках (`LuaHandle.cpp`, `widgets.lua`, `LuaOpenGL.cpp`, `RmlUi_Backend.cpp`).
    - Численных замеров не проводилось (`PARTIAL`/`UNVERIFIED` для производительности).

## Связанные материалы

- [Обзор производительности](../performance/index.md)
- [Производительность виджетов](../widgets/performance.md)
- [Производительность гаджетов](../gadgets/performance.md)
- [Оптимизировать Lua-запросы (кэш, пространственные выборки, watch-фильтры)](../cookbook/optimize-lua-queries.md)
- [Отладка и диагностика](../debugging/index.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Начало курса и список этапов](../getting-started/index.md)

## Следующий шаг

Вы прошли весь пошаговый курс. Переходите к готовым практическим проектам и выбирайте следующую механику: [Практические проекты](../projects/index.md).

<div class="lesson-nav" markdown>

[← Мультиплеер](09-multiplayer-test.md){ .md-button }

[Далее: практические проекты →](../projects/index.md){ .md-button .md-button--primary .lesson-next }

</div>
