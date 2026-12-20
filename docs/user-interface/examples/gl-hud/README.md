# gl-hud — HUD на Lua OpenGL

??? info "Источники и проверка достоверности"

    **Статус:** статическая проверка синтаксиса (`luac -p`); **в движке не запускался** (`PARTIAL`).

## Файлы

- `widget.lua` — виджет `Example GL HUD` (ресурсы команды, время игры, число выделенных юнитов).

## Установка

Скопируйте `widget.lua` в `LuaUI/Widgets/gl_hud_example.lua` вашей игры. Обработчик (legacy `cont/LuaUI/widgets.lua` или `LuaHandler/handler.lua`) загрузит его автоматически; виджет использует `Spring.GetViewGeometry()` и не зависит от того, передаёт ли менеджер аргументы в `DrawScreen`.

## Используемые API

- `Spring.GetMyTeamID()`, `Spring.GetTeamResources(teamID, "metal"|"energy")` — [`LuaSyncedRead.cpp#L1831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831)
- `Spring.GetGameSeconds()`, `Spring.GetSelectedUnits()`, `Spring.IsGUIHidden()`, `Spring.GetViewGeometry()`
- `gl.LoadFont`, `LuaFont:Begin/Print/End`, `gl.Rect`, `gl.Color`, `gl.DeleteFont` ([`LuaFonts.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L195), [`LuaOpenGL.cpp#L2988`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2988))

## Ожидаемый результат

Вверху экрана — тёмная полоса с акцентной линией и строкой `Metal … Energy … Time … Selected …`; при F5 (`HideInterface`) HUD скрывается, т. к. `DrawScreen` не вызывается движком.

## Ограничения и ошибки

- Шрифт `fonts/FreeSansBold.otf` входит в `cont/fonts` движка, но проверьте путь в вашей сборке; альтернатива — положить свой шрифт в игру и указать его путь.
- В `LuaMenu`/`LuaIntro` этот виджет работать не будет (это LuaUI-виджет; там другой API и нет `LuaUI`-менеджера).
- Если HUD не виден, проверьте `infolog.txt` на ошибки загрузки/`DrawScreen` и убедитесь, что интерфейс не скрыт (`Spring.IsGUIHidden()`).
- Если изменить позицию элемента, помните: `gl.Rect`/`gl.Text` используют координаты OpenGL (начало в левом нижнем углу, `y` растёт вверх); верхняя полоса — около `vsy - высота`.
