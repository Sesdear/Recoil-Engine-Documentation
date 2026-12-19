---
hide:
  - footer
---

# Урок 10. Оптимизация

**Цели:** научиться измерять и снижать нагрузку Lua-кода в Recoil: synced-логика, HUD, RmlUi, частая отрисовка, кэширование и профилирование.  
**Статус:** рекомендации основаны на исходниках (`LuaHandle.cpp`, `widgets.lua`, `LuaOpenGL.cpp`, `RmlUi_Backend.cpp`); численных замеров не проводилось (`PARTIAL`/`UNVERIFIED` для производительности).

## Предварительные знания

- Уроки 06–08; [../widgets/performance.md](../widgets/performance.md), [../gadgets/performance.md](../gadgets/performance.md), [../performance/index.md](../performance/index.md).

## 1. Измеряйте, прежде чем оптимизировать

- Локальные замеры в Lua: `Spring.GetTimer()`, `Spring.DiffTimers(t2, t1)` (время в секундах), `Spring.GetGameFrame()` ([`LuaUnsyncedRead.cpp#L784`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L784), [`LuaUnsyncedRead.cpp#L884`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L884)).
- FPS/время кадра: `Spring.GetFPS()`, `Spring.GetDrawSeconds()`, `Spring.GetDisplayTiming()` ([`LuaUnsyncedRead.cpp#L3813`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3813)).
- Отключайте подозрительные виджеты (`/luaui disablewidget<Name>`) и гаджеты (`/luarules` не имеет per-gadget disable в базовом менеджере без `handler=true`; используйте `DisableGadget` из полного `gadgetHandler`).
- Tracy-профилирование и встроенные `SCOPED_TIMER`-секции движка — см. [../performance/index.md](../performance/index.md).

Пример замера в `Update` (не оставляйте в релизе):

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

## 2. Synced-гаджеты

| Приём | Что делать | Источник |
|---|---|---|
| Троттлинг `GameFrame` | Выполнять периодическую логику не каждый кадр, а `frame % N == 0` (но состояние должно оставаться детерминированным) | [`LuaHandle.cpp#L869`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869) |
| Кэш `UnitDefs`-полей | `UnitDefs[id]` — прокси с `__index`; предвычисляйте нужные поля в таблицу `[unitDefID]` | [`LuaUnitDefs.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L100) |
| Локализация API | Кэшируйте `local spCreateUnit = Spring.CreateUnit` и т. п. | стандартная практика Lua; примеры движка: [`unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L120) |
| Избегать `SendToUnsynced` каждый кадр | Передавайте дельты/только при изменениях; копирование таблиц дорогое | [`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022) |
| Не использовать `SYNCED` в цикле | Каждое чтение создаёт копию | [`LuaSyncedTable.cpp#L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L86) |
| Осторожно с `Tick`-логикой | Тяжёлые операции разбивайте на кадры/очереди | — |

## 3. LuaUI-виджеты

- **`Update(dt)` vs `GameFrame`**: `Update` вызывается каждый draw-frame (при высоком FPS чаще 30 раз/с), `GameFrame` — каждый sim-кадр ([`main.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70), [`widgets.lua#L1107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1107)). Тяжёлые вычисления в `Update` снижают FPS; для логики, привязанной к симуляции, используйте `GameFrame`, для плавной анимации — `Update` с дешёвой интерполяцией.
- **Кэшируйте результаты `Spring.*`**: `GetSelectedUnits`, `GetTeamResources`, `GetAllUnits` возвращают новые таблицы; обновляйте их раз в кадр/по событию.
- **`IsAbove`** вызывается при каждом движении мыши/`Update`; держите проверку дешёвой, возвращайте `false` сразу при промахе.
- **Display lists/VBO/VAO** для статической геометрии; пересоздавайте по `ViewResize`/`FontsChanged`, удаляйте в `Shutdown` ([`LuaOpenGL.cpp#L6660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6660)).
- **Шрифты** загружайте один раз; используйте `font:Begin()/End()` для пакетной отрисовки текста ([`LuaFonts.cpp#L399`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L399)).
- **`DrawScreen` вызывается для всех виджетов**; ранний `return` при `Spring.IsGUIHidden()` или отсутствии данных экономит вызовы GL.
- **Safe-wrap**: при `SAFEWRAP=1` каждый call-in обёрнут в `pcall`; для горячих виджетов это добавляет накладные расходы, но `unsafe=true` отключает защиту от ошибок ([`widgets.lua#L686`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686)).

## 4. RmlUi

- **Обновляйте только изменившиеся поля** data model; присваивание `dm.x = ...` вызывает `DirtyVariable` ([`DataModel.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55)).
- **Вложенные таблицы:** `local t = dm:__GetTable()`, измените, затем один `dm:__SetDirty("topKey")`; не вызывайте `DirtyVariable` на каждый элемент массива.
- **Не обновляйте модель, если документ скрыт** (`document:Hide()`), и возобновляйте обновление при показе.
- **Стили:** не вызывайте `ReloadStyleSheet()` в цикле; держите статические стили в `.rcss`/`<style>`, меняйте классы (`SetClass`) вместо перегенерации DOM.
- **RmlUi обновляет/рендерит все контексты** в `RmlGui::Update`/`RenderFrame`; не создавайте контекст на каждый виджет без необходимости, используйте общий контекст (как в шаблоне `hud.rml`).
- **Ограничения:** `document:Show()/Hide()` и `RemoveDataModel` при `Shutdown` обязательны для предотвращения утечек ([`../user-interface/examples/rml-hud/widget.lua`](../user-interface/examples/rml-hud/widget.lua)).

## 5. Сравнение «до/после» на примере HUD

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

## 6. Проверка

- Синтаксис: `luac -p ...`.
- Запустите матч с включённым/выключенным виджетом, сравните FPS (`Spring.GetFPS()`) и `infolog.txt` на ошибки.
- При изменении synced-кода проверьте мультиплеер (урок 09) и `diagnose-desync` ([../cookbook/diagnose-desync.md](../cookbook/diagnose-desync.md)).

## Типичные ошибки оптимизации

- Преждевременная оптимизация без измерений.
- Кэширование `UnitID` без проверки `Spring.ValidUnitID` — ID переиспользуются после смерти юнита.
- Использование `os.clock`/`os.time` в synced для «оптимизации» — ломает детерминизм.
- Отключение `SAFEWRAP`/`unsafe=true` без понимания последствий: ошибка в call-in может уронить/рассинхронизировать игру.
- Забытые `gl.DeleteList`/`gl.DeleteFont`/`doc:Close` — утечки при перезагрузке.

## Ссылки

- [../performance/index.md](../performance/index.md) · [../widgets/performance.md](../widgets/performance.md) · [../gadgets/performance.md](../gadgets/performance.md) · [../cookbook/optimize-lua-queries.md](../cookbook/optimize-lua-queries.md)
- [../debugging/index.md](../debugging/index.md) · [../networking/desync.md](../networking/desync.md)

<div class="lesson-nav" markdown>

[← Мультиплеер](09-multiplayer-test.md){ .md-button }

[К списку уроков →](../getting-started/index.md){ .md-button .md-button--primary .lesson-next }

</div>
