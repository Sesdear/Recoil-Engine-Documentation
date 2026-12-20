# HUD: ресурсы, выбранные юниты, команды, мини-карта

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для API и порядка отрисовки; примеры не запускались в движке (`PARTIAL`).

HUD в Recoil строится LuaUI-виджетами (OpenGL `gl.*` или RmlUi). Встроенный C++ HUD движка (`DrawInterfaceWidgets`, resource bar, minimap, command panel) можно дополнять или заменять; при `Spring.IsGUIHidden()` (скрытие по F5/`HideInterface`) LuaUI `DrawScreen` не вызывается ([`Game.cpp#L1618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618), [`LuaUnsyncedRead.cpp#L2868`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2868)).

## Источники данных HUD (LuaUI, unsynced)

| Данные | API | Источник |
|---|---|---|
| Своя команда/игрок/альянс | `Spring.GetMyTeamID()`, `Spring.GetMyAllyTeamID()`, `Spring.GetMyPlayerID()` (алиасы `GetLocal*`) | [`LuaUnsyncedRead.cpp#L2733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2733) |
| Ресурсы команды | `Spring.GetTeamResources(teamID, "metal"|"energy")` → `current, storage, pull, income, expense, share, sent, received, excess` | [`LuaSyncedRead.cpp#L1831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831) |
| Время игры | `Spring.GetGameSeconds()`, `Spring.GetGameFrame()`, `Spring.GetGameSecondsInterpolated()` | [`LuaSyncedRead.cpp#L937`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L937) |
| Выделение | `Spring.GetSelectedUnits()`, `GetSelectedUnitsCount/Sorted/Counts` | [`LuaUnsyncedRead.cpp#L2791`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2791) |
| Команды | `Spring.GetActiveCmdDescs()`, `GetActiveCmdDesc(i)`, `GetActiveCommand()`, `GetDefaultCommand()` | [`LuaUnsyncedRead.cpp#L3867`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3867), [`LuaUnsyncedRead.cpp#L3925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3925) |
| Мини-карта | `Spring.GetMiniMapGeometry()`, `IsAboveMiniMap(x,y)` | [`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094), [`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214) |
| Геометрия view | `Spring.GetViewGeometry()` → `viewSizeX, viewSizeY, viewPosX, viewPosY` | [`LuaUnsyncedRead.cpp#L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946) |
| Настройки | `Spring.GetConfigInt/Float/String` | [`LuaUnsyncedRead.cpp#L4975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4975) |

> `Spring.GetTeamResources` — функция `LuaSyncedRead`, зарегистрированная и в LuaUI ([`LuaUI.cpp#L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128)); возвращаемые значения могут быть `nil` до инициализации команды/ресурсов.

## Минимальный HUD на OpenGL

```lua
-- LuaUI/Widgets/simple_hud.lua
function widget:GetInfo()
    return {
        name    = "Simple HUD",
        desc    = "Ресурсы, время и выделение",
        author  = "Me",
        layer   = 0,
        enabled = true,
    }
end

local font

function widget:Initialize()
    font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
end

function widget:Shutdown()
    if font then
        gl.DeleteFont(font)
    end
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end

    local vsx, vsy = Spring.GetViewGeometry()
    local team = Spring.GetMyTeamID()
    local metal, mStore = Spring.GetTeamResources(team, "metal")
    local energy, eStore = Spring.GetTeamResources(team, "energy")
    local secs = math.floor(Spring.GetGameSeconds() or 0)
    local selected = Spring.GetSelectedUnitsCount()

    -- панель сверху (OpenGL: y растёт вверх)
    gl.Color(0.06, 0.08, 0.12, 0.78)
    gl.Rect(0, vsy - 42, vsx, vsy)
    gl.Color(0.3, 0.7, 1.0, 1.0)
    gl.Rect(0, vsy - 44, vsx, vsy - 42)

    font:Begin()
    font:SetTextColor({ 1, 1, 1, 0.95 })
    font:Print(string.format("M %.0f/%.0f   E %.0f/%.0f   t %d s   selected %d",
        metal or 0, mStore or 0, energy or 0, eStore or 0, secs, selected),
        16, vsy - 27, 14, "v")
    font:End()
end
```

Точные сигнатуры:

- `gl.Rect(x1,y1,x2,y2)` ([`LuaOpenGL.cpp#L2988`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2988));
- `gl.LoadFont` ([`LuaFonts.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L195));
- `LuaFont:Print/SetTextColor` ([`LuaFonts.cpp#L278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L278), [`LuaFonts.cpp#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L572)).

Загружайте шрифт один раз в `Initialize`, не в `DrawScreen`.

## HUD на RmlUi

См. подробный пример в [examples/rml-hud/](examples/rml-hud/README.md): `widget.lua` создаёт контекст, модель (`metal`, `energy`, `time`, `selected`, `expanded`), загружает `hud.rml`, а в `Update(dt)` обновляет поля модели только при изменении.

RmlUi автоматически рендерит документ после LuaUI `DrawScreen` ([`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588)); RmlUi перехватывает мышь над интерактивными элементами раньше LuaUI ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

## Панели и компоновка

- **Верхняя панель ресурсов**: `Spring.GetTeamResources` + `DrawScreen` (пример выше) или RmlUi data model.
- **Панель выбранных юнитов**: `Spring.GetSelectedUnits()`, `GetSelectedUnitsSorted()` (группировка по `unitDefID`), `GetSelectedUnitsCounts()`; отрисовка портретов/моделей через `gl.UnitShape` или `gl.Texture` + `gl.TexRect`; см. [unit-selection.md](unit-selection.md) и [../widgets/drawing.md](../widgets/drawing.md).
- **Панель команд**: встроенная `layout.lua` (`LayoutButtons`/`CommandsChanged`) либо собственная отрисовка по `Spring.GetActiveCmdDescs()`; подробно — [command-panel.md](command-panel.md).
- **Мини-карта**: встроенная или slave-режим + `gl.DrawMiniMap`; подробно — [minimap.md](minimap.md).
- **Скрытие стандартного HUD**: `/hideinterface` (F5) скрывает встроенный HUD и не вызывает LuaUI `DrawScreen` ([`Game.cpp#L1618`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618)).
- `Spring.SetDrawSelectionInfo(false)` отключает встроенную плашку «Selected Units» ([`LuaUnsyncedCtrl.cpp#L2952`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2952)).
- `Spring.SetDrawSky/Ground/Water` управляют отрисовкой мира ([`LuaUnsyncedCtrl.cpp#L4516`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4516)).

## Производительность

- Кэшируйте шрифты, display lists, текстуры; не вызывайте `gl.LoadFont`/`gl.CreateList` в `DrawScreen`.
- Не запрашивайте `GetSelectedUnits()`/`GetTeamResources()` чаще одного раза за кадр; в RmlUi обновляйте только изменившиеся поля.
- Проверяйте `Spring.IsGUIHidden()`; настройки мини-карты см. в [minimap.md](minimap.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| HUD не виден | `DrawScreen` не вызывается (скрыт интерфейс) или ошибка в call-in | Проверьте `Spring.IsGUIHidden()` и `infolog.txt` на `Error in DrawScreen` |
| HUD рисуется не вверху, а внизу | `gl` использует начало в левом нижнем углу | Для верхней панели используйте `y` около `vsy - высота`, для нижней — около `0` |
| `GetTeamResources` вернул `nil` | Ресурсы команды ещё не инициализированы или неверный `teamID` | Подставляйте `or 0`; проверяйте `Spring.GetMyTeamID()` |
| `gl.LoadFont` вызывается каждый кадр | Шрифт загружается в `DrawScreen` | Загрузите в `Initialize`, удалите в `Shutdown` |
| RmlUi-HUD не обновляется | Поля модели меняются без уведомления или модель не сохранена | Сохраняйте `dm` и меняйте поля только при изменении; см. [rmlui.md](rmlui.md) |
| Слишком низкий FPS с HUD | Тяжёлые запросы/отрисовка каждый кадр | Кэшируйте данные и геометрию; см. [../widgets/performance.md](../widgets/performance.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CGame::Draw` вызывает `eventHandler.DrawScreenEffects()`, затем `hudDrawer->Draw`, `DrawInputReceivers` (включая LuaUI `DrawScreen`), `DrawInterfaceWidgets`, `RmlGui::RenderFrame`, курсор и `DrawScreenPost` ([`Game.cpp#L1579`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1579), [`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588), [`Game.cpp#L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1591)).
    - `DrawInputReceivers` при `hideInterface == true` не вызывает `luaInputReceiver->Draw()`; рисуется только dual-screen мини-карта ([`Game.cpp#L1619`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1619)).
    - `LuaSyncedRead::GetTeamResources` возвращает 9 значений (`res, storage, pull, income, expense, share, sent, received, excess`); `GetSelectedUnitsCount` возвращает `selectedUnits.size()` ([`LuaSyncedRead.cpp#L1831`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831), [`LuaUnsyncedRead.cpp#L2838`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2838)).
    - `LuaFont:Print`/`gl.Text` требуют включённого drawing (`SetDrawingEnabled` на время Draw-call-in'а); `gl.LoadFont` возвращает `LuaFont` (nil при ошибке) с параметрами по умолчанию `14, 2, 15.0` ([`LuaFonts.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L195), [`LuaHandle.cpp#L3109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109)).
    - RmlUi инициализируется только в `CLuaUI` и рендерится после LuaUI `DrawScreen`; RmlUi перехватывает ввод раньше LuaUI ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152), [`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: источники данных HUD, порядок отрисовки и скрытия интерфейса сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: пример HUD не запускался в движке; в headless-режиме `gl.*` не выполняется.
    - [examples/gl-hud/README.md](examples/gl-hud/README.md) · [examples/rml-hud/README.md](examples/rml-hud/README.md) — готовые примеры HUD (`PARTIAL`).

## Связанные материалы

- [Обзор UI](index.md) · [RmlUi](rmlui.md) · [Мини-карта](minimap.md) · [Панель команд](command-panel.md) · [Выделение юнитов](unit-selection.md)
- [Рисование виджетов](../widgets/drawing.md) · [События и ввод](../widgets/events-and-input.md) · [Производительность виджетов](../widgets/performance.md)
- [Примеры UI](examples/README.md) · [Проект 15-game-hud](../projects/15-game-hud.md) · [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)

## Следующий шаг

Изучите [панель команд](command-panel.md) и [мини-карту](minimap.md), чтобы собрать полноценный игровой HUD.

<div class="lesson-nav" markdown>

[← Панель команд](command-panel.md){ .md-button }

[Далее: Мини-карта →](minimap.md){ .md-button .md-button--primary .lesson-next }

</div>
