# Производительность виджетов

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для механизмов вызова/кэширования и предупреждений; конкретные цифры производительности не измерялись (`UNVERIFIED`).

Виджеты `LuaUI` выполняются в клиентском процессе и вызываются каждый кадр, поэтому их код напрямую влияет на FPS и отзывчивость интерфейса. Здесь собрано, какие механизмы дороже всего, что кэшировать и как измерить нагрузку.

## Что именно стоит денег

| Механизм | Частота | Почему дорого | Источник |
|---|---|---|---|
| `widget:Update(dt)` | каждый draw-frame | Вызывается для каждого активного виджета; `dt` — реальное время кадра | [`main.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70), [`widgets.lua#L1107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1107) |
| `widget:DrawScreen()` | каждый кадр | Вызовы Lua/OpenGL; при `RmlUi` контексты обновляются каждый кадр отдельно | [`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282), [`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366) |
| `IsAbove(x, y)` | при движении мыши/`Update`, для каждого виджета до первого `true` | Перебор виджетов; в legacy `WidgetAt`/`IsAbove` линейный поиск | [`widgets.lua#L1535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1535) |
| `GameFrame(frame)` | каждый sim-кадр (~30/с) | В LuaUI приходит как событие; в отличие от `Update` не привязан к FPS, но так же вызывает Lua | [`LuaHandle.cpp#L869`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869) |
| `DrawScreenPost`, `DrawScreenEffects` | каждый кадр | Дополнительные проходы Lua/GL | [`LuaHandle.cpp#L3127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3127) |
| `pcall`-обёртка safe-wrap | на каждый call-in | При `SAFEWRAP=1` каждый call-in каждого виджета обёрнут в `pcall`; `unsafe=true` отключает обёртку | [`widgets.lua#L620`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L620), [`widgets.lua#L686`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686) |
| `Spring.GetSelectedUnits*`, `UnitDefs[...]` | по вызову | Возвращают новые таблицы/прокси-таблицы; в горячем цикле кэшируйте | [`LuaUnsyncedRead.cpp#L2791`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2791) |
| `RmlUi` data model updates | на изменение/кадр | Обновление всех контекстов в `RmlGui::Update`; `DirtyVariable` вызывает перерисовку привязанных узлов | [`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366), [`DataModel.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55) |

## Практические правила

1. **Разделяйте `Update` и `GameFrame`.** `Update(dt)` — для плавной анимации/интерполяции UI; `GameFrame(n)` — для событий, привязанных к симуляции. В `Update` не делайте тяжёлых запросов к `Spring.*` каждый кадр.
2. **Кэшируйте размеры.** Обновляйте `vsx, vsy` в `ViewResize` (legacy) или берите из аргументов `DrawScreen` (`LuaHandler`), а не вызывайте `Spring.GetViewGeometry()` в глубоких циклах. В legacy `widgetHandler:GetViewSizes()` возвращает сохранённые значения, обновляемые в `DrawScreen` ([`widgets.lua#L1078`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1078), [`widgets.lua#L1256`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1256)).
3. **Кэшируйте display lists/VBO/VAO и шрифты.** Создавайте в `Initialize`/`ViewResize`/`FontsChanged`, удаляйте в `Shutdown`; не создавайте каждый кадр.
4. **Скрывайте виджеты, когда они не нужны.** Проверяйте `Spring.IsGUIHidden()` (F5 `HideInterface`) в `DrawScreen` и возвращайтесь сразу; при `RmlUi` скрывайте документ `document:Hide()` и не обновляйте модель, если UI не видим.
5. **Ограничивайте `IsAbove`.** Возвращайте `false` быстро для далёких координат; проверяйте `minimized`/`hideInterface` для мини-карты.
6. **Не делайте тяжёлый `DrawScreen`.** Разбивайте на кэшируемые части; `gl.Text` с большим количеством строк дорог — используйте `font:Begin()/End()` и минимизируйте вызовы.
7. **Избегайте лишних перерисовок RmlUi.** Меняйте `dm_handle.field = v` только при реальном изменении; для вложенных таблиц используйте `__GetTable()` и один `__SetDirty(topLevelKey)` после пакета изменений.
8. **Ошибки и safe-wrap.** При `SAFEWRAP=1` ошибка в call-in приводит к удалению виджета и записи в лог; не используйте `unsafe=true` без необходимости, но для горячих виджетов учитывайте стоимость `pcall`.
9. **Отключайте отладочные `Spring.Echo` в `GameFrame`/`Update`.** `pgl()`/`pwl()` и `Spring.Echo` в цикле создают нагрузку и засоряют лог.

## Профилирование

- Встроенные Lua-метрики: `Spring.GetLuaMemUsage()` (8 чисел о памяти Lua-обработчика и глобалов в КБ/тысячах аллокаций), `Spring.GetFPS()`, `Spring.GetDrawSeconds()`, `Spring.GetDisplayTiming()`, `Spring.GetDrawFrame()`.
- `/luaui disable` и выборочное отключение виджетов (`DisableWidget`/`/luaui disablewidget<Name>`) помогают локализовать виновника.
- Подробнее о профилировании и Tracy — [../performance/index.md](../performance/index.md), [../performance/profiling.md](../performance/profiling.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| FPS падает при открытом HUD | Тяжёлый `Update`/`DrawScreen` каждый кадр | Отключите виджет через `/luaui disablewidget<Name>` и сравните FPS; кэшируйте данные и геометрию |
| Скачки памяти | Создание таблиц/строк в `Update`/`GameFrame`/`DrawScreen` | Вынесите временные таблицы за пределы цикла; обновляйте реже |
| Дорогой поиск `IsAbove` | Линейный перебор виджетов и вычисления в каждом `IsAbove` | Возвращайте `false` по простой проверке границ; кэшируйте прямоугольник |
| Шрифт/список создаётся каждый кадр | `gl.LoadFont`/`gl.CreateList` внутри `DrawScreen` | Создавайте в `Initialize`, пересоздавайте в `ViewResize`/`FontsChanged`, удаляйте в `Shutdown` |
| RmlUi постоянно перерисовывает панель | Запись полей модели каждый кадр без сравнения | Меняйте поле только при изменении значения; группируйте изменения вложенных таблиц |
| Неверные измерения `GetLuaMemUsage` | Вызов из synced-контекста | Функция доступна только в unsynced (LuaUI, unsynced LuaRules, menu); вызывайте из виджета |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaUI` вызывает `eventHandler.Update()` (в том числе `widgetHandler:Update(dt)`), затем на каждом draw-frame `eventHandler.DrawWorld`/`DrawScreen`/`DrawScreenPost`; `Update(dt)` получает `dt` из `Spring.GetLastUpdateSeconds()` ([`main.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70), [`widgets.lua#L1107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1107)).
    - `SafeWrapWidget`/`SafeWrapFunc` создают новую функцию-обёртку с `pcall` для каждого call-in при `SAFEWRAP=1`; при ошибке `RemoveWidget` удаляет виджет ([`widgets.lua#L620`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L620), [`widgets.lua#L686`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686)).
    - `GetViewSizes` в legacy возвращает `xViewSize, yViewSize`, обновляемые в `DrawScreen` через `SetViewSize`; в `LuaHandler` аргументы `DrawScreen` пробрасываются из `CLuaHandle::DrawScreenCommon` ([`widgets.lua#L1078`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1078), [`LuaHandle.cpp#L3092`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3092)).
    - `Spring.GetLuaMemUsage` возвращает 8 значений: аллокации и память Lua-обработчика, глобалов, unsynced- и synced-глобалов в килобайтах и тысячах аллокаций ([`LuaUnsyncedRead.cpp#L676`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L676)).
    - `Spring.GetDrawSeconds` возвращает время в секундах; `GetDrawFrame` — номер draw-кадра; `GetDisplayTiming` — границы/длительности этапов кадра ([`LuaUnsyncedRead.cpp#L3666`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3666), [`LuaUnsyncedRead.cpp#L1237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1237), [`LuaUnsyncedRead.cpp#L858`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L858)).
    - RmlUi обновляет контексты в `RmlGui::Update` и рендерит в `RenderFrame`; запись поля `dm.field` вызывает `DirtyVariable(field)`, что помечает связанные узлы грязными ([`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366), [`DataModel.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55)).
    - Тяжёлый `DrawScreen` в LuaUI выполняется внутри `CGame::DrawInputReceivers` до `RmlGui::RenderFrame` и курсора ([`Game.cpp#L1619`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1619)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: точки вызова и кэширование проверены по исходникам на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `UNVERIFIED`: численные замеры и пороги производительности не выполнялись.
    - См. также [drawing.md](drawing.md), [lifecycle.md](lifecycle.md), [производительность движка](../performance/index.md).

## Связанные материалы

- [Обзор Widgets](index.md) · [Жизненный цикл](lifecycle.md) · [Рисование](drawing.md) · [Обмен данными](widget-communication.md)
- [Производительность Gadgets](../gadgets/performance.md)
- [Производительность движка](../performance/index.md) · [Профилирование](../performance/profiling.md)
- [Урок 10. Оптимизация](../tutorials/10-optimization.md)

## Следующий шаг

Вернитесь к [обзору раздела UI](../user-interface/index.md) или переходите к [следующему разделу — рендерингу](../rendering/index.md).

<div class="lesson-nav" markdown>

[← Обмен данными](widget-communication.md){ .md-button }

[Далее: Gadgets →](../gadgets/index.md){ .md-button .md-button--primary .lesson-next }

</div>
