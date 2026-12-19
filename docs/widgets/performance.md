# Производительность виджетов

**Статус:** `VERIFIED_SOURCE` для механизмов вызова/кэширования и предупреждений; конкретные цифры производительности не измерялись (`UNVERIFIED`).

## Что именно стоит денег

| Механизм | Частота | Почему дорого | Источник |
|---|---|---|---|
| `widget:Update(dt)` | каждый draw-frame | Вызывается для каждого активного виджета; `dt` — реальное время кадра | [`main.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70), [`widgets.lua#L1107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1107) |
| `widget:DrawScreen()` | каждый кадр | Вызовы Lua/OpenGL; при `RmlUi` контексты обновляются каждый кадр отдельно | [`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282), [`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366) |
| `IsAbove(x, y)` | каждый `Update`/движение мыши, для каждого виджета до первого `true` | Перебор виджетов; в legacy `WidgetAt`/`IsAbove` линейный поиск | [`widgets.lua#L1535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1535) |
| `GameFrame(frame)` | каждый sim-кадр (~30/с) | В LuaUI приходит как событие; в отличие от `Update` не привязан к FPS, но так же вызывает Lua | [`LuaHandle.cpp#L869`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869) |
| `DrawScreenPost`, `DrawScreenEffects` | каждый кадр | Дополнительные проходы Lua/GL | [`LuaHandle.cpp#L3127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3127) |
| `pcall`-обёртка safe-wrap | на каждый call-in | При `SAFEWRAP=1` каждый call-in каждого виджета обёрнут в `pcall`; `unsafe=true` отключает обёртку | [`widgets.lua#L620`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L620), [`widgets.lua#L686`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686) |
| `Spring.GetSelectedUnits*`, `UnitDefs[...]` | по вызову | Возвращают новые таблицы/прокси-таблицы; в горячем цикле кэшируйте | [`LuaUnsyncedRead.cpp#L2791`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2791), [`doc/site/content/docs/guides/getting-started/unit-types-basics.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/unit-types-basics.md) |
| `RmlUi` data model updates | на изменение/кадр | Обновление всех контекстов в `RmlGui::Update`; `DirtyVariable` вызывает перерисовку привязанных узлов | [`RmlUi_Backend.cpp#L366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_Backend.cpp#L366), [`DataModel.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55) |

## Практические правила

1. **Разделяйте `Update` и `GameFrame`.** `Update(dt)` для плавной анимации/интерполяции UI; `GameFrame(n)` для событий, привязанных к симуляции. В `Update` не делайте тяжёлых запросов к `Spring.*` каждый кадр.
2. **Кэшируйте размеры.** Обновляйте `vsx, vsy` в `ViewResize` (legacy) или берите из аргументов `DrawScreen` (`LuaHandler`), а не вызывайте `Spring.GetViewGeometry()` в глубоких циклах. В legacy `widgetHandler:GetViewSizes()` возвращает сохранённые значения, обновляемые в `DrawScreen` ([`widgets.lua#L1078`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1078), [`widgets.lua#L1256`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1256)).
3. **Кэшируйте display lists/VBO/VAO и шрифты.** Создавайте в `Initialize`/`ViewResize`/`FontsChanged`, удаляйте в `Shutdown`; не создавайте каждый кадр. Пользовательские шрифты кэшируйте (`gl.LoadFont` один раз).
4. **Скрывайте виджеты, когда они не нужны.** Проверяйте `Spring.IsGUIHidden()` (F5 `HideInterface`) в `DrawScreen` и возвращайтесь сразу ([`LuaUnsyncedRead.cpp#L2868`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2868)); при `RmlUi` скрывайте документ `document:Hide()` и не обновляйте модель, если UI не видим.
5. **Ограничивайте `IsAbove`.** Возвращайте `false` быстро для далёких координат; проверяйте `minimized`/`hideInterface` для мини-карты.
6. **Не делайте тяжёлый `DrawScreen`.** Разбивайте на кэшируемые части; `gl.Text` с большим количеством строк дорог — используйте `font:Begin()/End()` и минимизируйте вызовы.
7. **Избегайте лишних перерисовок RmlUi.** Меняйте `dm_handle.field = v` только при реальном изменении; для вложенных таблиц используйте `__GetTable()` и один `__SetDirty(topLevelKey)` после пакета изменений ([`DataModel.cpp#L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/DataModel.cpp#L55), [`SolLuaDataModel.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/plugin/SolLuaDataModel.h)).
8. **Ошибки и safe-wrap.** При `SAFEWRAP=1` ошибка в call-in приводит к удалению виджета и записи в лог; не используйте `unsafe=true` без необходимости, но для горячих виджетов учитывайте стоимость `pcall`.
9. **Отключайте отладочные `Spring.Echo` в `GameFrame`/`Update`.** `pgl()`/`pwl()` и `Spring.Echo` в цикле создают нагрузку и засоряют лог.

## Профилирование

- Встроенные Lua-метрики: `Spring.GetLuaMemUsage(unit?)`/`Spring.GetLuaMemUsage`, `Spring.GetFPS()`, `Spring.GetDrawSeconds()`, `Spring.GetDisplayTiming()`, `Spring.GetDrawFrame()` ([`LuaUnsyncedRead.cpp#L1237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1237), [`LuaUnsyncedRead.cpp#L3813`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3813)).
- Консольная команда `/luaui disable` и выборочное отключение виджетов (`DisableWidget`/`/luaui disablewidget<Name>`) помогают локализовать виновника.
- Подробнее о профилировании и Tracy — [../performance/index.md](../performance/index.md) (если страница доступна в вашей сборке документации).

## Ссылки

- [lifecycle.md](lifecycle.md) · [drawing.md](drawing.md) · [../user-interface/rmlui.md](../user-interface/rmlui.md)
