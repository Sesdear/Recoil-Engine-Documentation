# Рисование виджетов (Lua OpenGL)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (по `rts/Lua/LuaOpenGL.cpp`, `LuaFonts.cpp`, `LuaVBOImpl.cpp`, `LuaVAOImpl.cpp`, `LuaHandle.cpp`). Примеры в движке не запускались (`PARTIAL`).

Страница описывает, как виджеты `LuaUI` рисуют через `gl` (OpenGL) и константы `GL.*`: в каких call-in'ах это разрешено, какие примитивы и шрифты доступны, как кэшировать геометрию и какие ограничения есть у мини-карты, мира и современных VBO/VAO.

## Когда и где можно рисовать

Виджеты рисуют через глобальную таблицу `gl` (и константы `GL.*`) внутри Draw-call-in'ов. Вызов `gl.*` вне Draw-call-in'а приводит к ошибке вида `OpenGL calls can only be used in Draw() call-ins, or while creating display lists` ([`LuaOpenGL.cpp#L1173`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1173), [`LuaFonts.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L95)).

Движок включает флаг рисования на время Draw-call-in'ов: `DrawWorld`, `DrawWorldPreUnit`, `DrawGenesis`, `DrawScreen`, `DrawScreenEffects`, `DrawScreenPost`, `DrawInMiniMap` и др. ([`LuaHandle.cpp#L2885`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2885), [`LuaHandle.cpp#L3109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109)).

Полный справочник функций и констант: [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md), [gl-02.md](../lua-api/namespaces/gl-02.md), [gl-03.md](../lua-api/namespaces/gl-03.md), [luafont.md](../lua-api/namespaces/luafont.md), [vbo.md](../lua-api/namespaces/vbo.md), [vao.md](../lua-api/namespaces/vao.md). Обзор рендера — [../rendering/index.md](../rendering/index.md).

## Фазы и когда что рисовать

| Call-in | Назначение | Источник |
|---|---|---|
| `DrawGenesis` | Перед сценой; обновление текстур/шейдеров/кэшей | [`LuaHandle.cpp#L2918`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2918) |
| `DrawWorld` | Мировые объекты/маркеры; движок уже нарисовал часть мира | [`LuaHandle.cpp#L2927`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2927) |
| `DrawWorldPreUnit` | До юнитов/фич | [`LuaHandle.cpp#L2933`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2933) |
| `DrawWorldShadow`, `DrawWorldReflection`, `DrawWorldRefraction` | Дополнительные проходы мира | [`LuaHandle.cpp#L2957`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2957) |
| `DrawScreen` | 2D HUD в экранных координатах; вызывается в `DrawInputReceivers` до `RmlGui::RenderFrame` | [`LuaHandle.cpp#L3109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109), [`Game.cpp#L1579`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1579) |
| `DrawScreenEffects` / `DrawScreenPost` | Пост-эффекты и оверлей поверх кадра/курсора | [`LuaHandle.cpp#L3127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3127), [`LuaHandle.cpp#L3142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3142) |
| `DrawInMiniMap` | Содержимое мини-карты (`xSize`, `ySize` аргументы) | [`LuaHandle.cpp#L3197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3197) |
| `DrawBuildSquare` | Отрисовка сетки/подсветки при постройке | [`LuaHandle.cpp#L3021`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3021) |

**Порядок слоёв.** В legacy `widgets.lua` Draw-call-in'ы обходятся через `ripairs`: виджеты с большим `layer` вызываются **раньше**, с меньшим — позже (позже нарисованное перекрывает более раннее) ([`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282), [`widgets.lua#L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1295)).

В `LuaHandler` тот же принцип для Draw-префикса: `CreateHookFunc` использует `rev_iter` для имён, начинающихся с `Draw` ([`handler.lua#L956`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L956)).

**Координаты:** `gl` рисует в экранных координатах с началом в левом нижнем углу (`y` растёт вверх). `Spring.GetViewGeometry()` возвращает `viewSizeX, viewSizeY, viewPosX, viewPosY`; верхняя граница экрана — `viewSizeY`.

## Базовые примитивы

| API | Сигнатура/назначение | Ссылка |
|---|---|---|
| `gl.Color` | `gl.Color(r,g,b[,a])`, `gl.Color({r,g,b,a})`; задаёт текущий цвет | [`LuaOpenGL.cpp#L3142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3142) |
| `gl.BeginEnd` | `gl.BeginEnd(GL.QUADS, function() gl.Vertex(...) end, ...)` | [`LuaOpenGL.cpp#L2547`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2547) |
| `gl.Shape` | `gl.Shape(GL.TRIANGLES, {{v={x,y,z}, c={r,g,b,a}, t={u,v}, n={x,y,z}}, ...})` | [`LuaOpenGL.cpp#L2501`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2501), [`LuaOpenGL.cpp#L2380`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2380) |
| `gl.Rect` / `gl.TexRect` | Прямоугольник/текстурированный прямоугольник; `TexRect` поддерживает `s,t` координаты | [`LuaOpenGL.cpp#L2988`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2988), [`LuaOpenGL.cpp#L3007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3007) |
| `gl.Texture` | Включить/выключить текстуру, загрузить/привязать текстуру | [`LuaOpenGL.cpp#L4199`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4199) |
| `gl.Text` | `gl.Text(text, x, y[, size, options])`; `options` — комбинация `c/r` (гориз.), `a/t/v/x/b/d` (верт.), `o/O/s` (outline/shadow), `n` (без округления) | [`LuaOpenGL.cpp#L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1545), [`LuaOpenGL.cpp#L1565`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1565) |
| `gl.GetTextWidth/Height` | Метрики текста текущего шрифта | [`LuaOpenGL.cpp#L1628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1628), [`LuaOpenGL.cpp#L1643`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1643) |
| `gl.RenderToTexture` | Рендер в текстуру/FBO | [`LuaOpenGL.cpp#L4713`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4713) |

### Шрифты `LuaFont`

`gl.Texture` и `gl.LoadFont`/`LuaFont` работают с собственными текстурами/шрифтами. Для текста с загруженным шрифтом используйте `font:Print(...)`, `font:Begin()`, `font:End()` (см. [../lua-api/namespaces/luafont.md](../lua-api/namespaces/luafont.md)):

```lua
function widget:Initialize()
    widget.font = gl.LoadFont("fonts/FreeSansBold.otf", 16, 2, 15.0)
end

function widget:DrawScreen()
    local vsx, vsy = Spring.GetViewGeometry()
    widget.font:Begin()
    widget.font:SetTextColor({ 1, 1, 1, 0.95 })
    widget.font:Print("HUD", vsx * 0.5, vsy - 24, 16, "cs")
    widget.font:End()
end

function widget:Shutdown()
    if widget.font then
        gl.DeleteFont(widget.font)
    end
end
```

`gl.LoadFont(fontFile, size?, outlineWidth?, outlineWeight?)` возвращает `LuaFont` (по умолчанию `size=14`, `outlineWidth=2`, `outlineWeight=15.0`); `LuaFont:Print(text, x, y, size?, options?)` рисует в экранных координатах. Шрифт загружается вне Draw-call-in'а, но рисовать им можно только внутри Draw.

## Состояние, матрицы и отсечение

- **Матрицы:** `gl.PushMatrix()`, `gl.PopMatrix()`, `gl.Translate(x,y,z)`, `gl.Scale(x,y,z)`, `gl.Rotate(angle,x,y,z)`, `gl.LoadIdentity()`, `gl.GetMatrixData(type[, index])` ([`LuaOpenGL.cpp#L6119`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6119), [`LuaOpenGL.cpp#L5684`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L5684), [`LuaOpenGL.cpp#L6218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6218)).
- **Смешивание:** `gl.Blending(true/false/"alpha"/"add"/"modulate"/...)`, `gl.BlendFunc(src, dst)` ([`LuaOpenGL.cpp#L3613`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3613)).
- **Глубина:** `gl.DepthTest(false)` для 2D HUD; `gl.DepthTest(GL.LEQUAL)` при 3D ([`LuaOpenGL.cpp#L3453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3453)).
- **Отсечение/вьюпорт:** `gl.Scissor(x, y, w, h)` / `gl.Scissor(false)` — координаты учитывают `viewPosX/viewPosY`; `gl.Viewport(x,y,w,h)` ([`LuaOpenGL.cpp#L3336`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3336), [`LuaOpenGL.cpp#L3377`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3377)).
- В legacy `widgets.lua` при `SAFEDRAW=true` вокруг Draw-вызовов добавляется `gl.PushAttrib(GL.ALL_ATTRIB_BITS)`/`gl.PopAttrib()`, но по умолчанию `SAFEDRAW=false` ([`widgets.lua#L646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L646), [`config.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L14)), поэтому состояние GL нужно восстанавливать самостоятельно.

## Display lists и кэширование геометрии

`gl.CreateList(func, ...)` компилирует вызовы GL в display list и возвращает `listID` (0 при ошибке).

- `gl.CallList(listID)` вызывает список; `gl.DeleteList(listID)` удаляет его ([`LuaOpenGL.cpp#L6660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6660), [`LuaOpenGL.cpp#L6713`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6713), [`LuaOpenGL.cpp#L6737`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6737)).
- Кэш нужно пересоздавать при `ViewResize`/`FontsChanged` и удалять в `Shutdown`.

```lua
function widget:CreatePanel()
    return gl.CreateList(function()
        gl.Color(0.08, 0.1, 0.14, 0.85)
        gl.Rect(0, 0, 320, 64)
        gl.Color(0.25, 0.7, 1.0, 1.0)
        gl.Rect(0, 0, 320, 2)
    end)
end

function widget:Initialize()
    widget.panelList = widget:CreatePanel()
end

function widget:DrawScreen()
    gl.PushMatrix()
    gl.Translate(16, 16, 0)
    gl.CallList(widget.panelList)
    gl.PopMatrix()
end

function widget:Shutdown()
    gl.DeleteList(widget.panelList)
end
```

Официальный пример кэширования — `gui_hilight_unit.lua` ([`cont/examples/Widgets/gui_hilight_unit.lua#L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_hilight_unit.lua#L135)).

## Мини-карта и `DrawInMiniMap`

- `gl.SlaveMiniMap(true)` переключает мини-карту в slave-режим; иначе `gl.DrawMiniMap` выдаёт ошибку `can only be used if the minimap is in slave mode` ([`LuaOpenGL.cpp#L1352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1352), [`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
- `gl.ConfigMiniMap(px, py, sx, sy)` задаёт геометрию мини-карты в пикселях ([`LuaOpenGL.cpp#L1367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1367)).
- `gl.DrawMiniMap(defaultTransform?)` можно вызывать только внутри `DrawScreen` (сообщение об ошибке упоминает `DrawScreenItems`) ([`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
- `gl.DrawMiniMapIcons(left, top, right, bottom, iconSize, allyTeam?, fullView?, highlightSelected?, rotation?)` рисует иконки юнитов для прямоугольника в мировых координатах без самой мини-карты; для чужого `allyTeam`/`fullView` требуется full-read handle ([`LuaOpenGL.cpp#L1434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1434), [`LuaOpenGL.cpp#L1455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1455)).
- Подробная интеграция: [../user-interface/minimap.md](../user-interface/minimap.md).

## Мир и модели

`gl.Unit(unitID, ...)`, `gl.UnitShape(unitDefID, teamID, ...)`, `gl.UnitRaw(...)`, `gl.UnitPiece(...)`, `gl.Feature(...)`, `gl.FeatureShape(...)`, `gl.DrawGroundCircle/Quad(...)` позволяют рисовать юнитов/фичи/маркеры в мире.

- Сигнатуры зависят от версии и описаны в [`LuaOpenGL.cpp#L1847`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1847) и [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md).
- `gl.UnitRaw` не применяет трансформацию и по умолчанию не вызывает `DrawUnit` (защита от рекурсии) ([`LuaOpenGL.cpp#L1856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1856)).
- В `LuaMenu` и `LuaIntro` часть этих функций удалена (`PUSHNIL` в `RemoveSomeOpenGLFunctions`) ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).

## Современный путь: VBO/VAO и шейдеры

Для массовой геометрии используйте GPU-буферы и шейдеры:

- буферы: `gl.GetVBO(target, dynamic)`, `vbo:Define(count, attrs)`, `vbo:Upload(data)`;
- вершинные массивы: `gl.GetVAO()`, `vao:AttachVertexBuffer/AttachInstanceBuffer/AttachIndexBuffer`, `vao:DrawArrays/DrawElements`;
- шейдеры: `gl.CreateShader(spec)`, `gl.UseShader(id)`.

Ссылки на реализацию: [`LuaVBOImpl.cpp#L499`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L499), [`LuaVAOImpl.cpp#L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L94), [`LuaVAOImpl.cpp#L368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L368), [`LuaShaders.cpp#L624`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp#L624).

Пошаговый пример с определением атрибутов и загрузкой данных — в [../rendering/index.md](../rendering/index.md) и исходном руководстве [`doc/site/content/docs/guides/rendering/lua-vbo-vao/_index.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/rendering/lua-vbo-vao/_index.md). Для UI на VBO/VAO нужен собственный шейдер и `gl.UseShader`; мировой рендер с UBO описан в [`making-shaders.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/rendering/making-shaders.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `OpenGL calls can only be used in Draw() call-ins` | Вызов `gl.*` из `Initialize`/`Update`/`MousePress` | Перенесите вызовы в `DrawScreen`/`DrawWorld`/`DrawInMiniMap` (создание шрифта/списка возможно в `Initialize`) |
| Элементы HUD не видны или смещены по вертикали | `gl` использует начало в левом нижнем углу (`y` вверх), а не сверху вниз | Для верхней панели используйте `vsy - высота`, для нижней — `0`; помните, что координаты мыши LuaUI тоже в GL-координатах |
| `gl.DrawMiniMap()` выбрасывает ошибку | Вызов не в `DrawScreen` или мини-карта не в slave-режиме | Включите `gl.SlaveMiniMap(true)` и рисуйте в `DrawScreen`; см. [../user-interface/minimap.md](../user-interface/minimap.md) |
| `gl.CallList` ничего не рисует | Список создан с ошибкой (`listID == 0`) | Проверьте, что `gl.CreateList` вернул ненулевой ID, и логируйте ошибку создания списка |
| Текст пропадает или цвет не тот | `gl.Text` без `gl.Color` или шрифт не загружен/не выгружен | Устанавливайте `gl.Color` перед текстом; загружайте шрифт один раз в `Initialize`, удаляйте в `Shutdown` |
| Тяжёлый DrawScreen снижает FPS | Создание списков/VBO/шрифтов каждый кадр или тысячи `gl.Text` | Кэшируйте геометрию и шрифты, используйте `font:Begin()/End()` и `gl.CreateList` |
| В `LuaMenu` не работают `gl.Unit`/`gl.DrawMiniMap` | Часть OpenGL-функций удалена в меню | Используйте только доступные в меню функции; RmlUi в меню недоступен |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CheckDrawingEnabled` (`LuaOpenGL::IsDrawingEnabled(L)`) проверяется в большинстве `gl.*`-функций; флаг выставляется в `CLuaHandle::Draw*` (`SetDrawingEnabled(L, true)` до вызова и `false` после) и в `gl.CreateList` на время компиляции списка ([`LuaOpenGL.cpp#L1173`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1173), [`LuaHandle.cpp#L3109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109), [`LuaOpenGL.cpp#L6660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6660)).
    - `CLuaHandle::DrawScreenCommon` вызывает глобальный `DrawScreen` с двумя аргументами (`viewSizeX`, `viewSizeY`) и включает drawing; legacy `LuaUI/main.lua` оборачивает `DrawScreen(vsx, vsy)` и вызывает `widgetHandler:SetViewSize`/`widgetHandler:DrawScreen()` без передачи размеров виджетам, а `LuaHandler` пробрасывает аргументы в хук ([`LuaHandle.cpp#L3092`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3092), [`main.lua#L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L130)).
    - `LuaOpenGL::Text` разбирает строку опций по символам: `'c'` центр, `'r'` право, `'a'` ascender, `'t'` top, `'v'` vcenter, `'x'` baseline, `'b'` bottom, `'d'` descender, `'o'/'O'` outline, `'s'` shadow, `'n'` без округления; по умолчанию `size=12` ([`LuaOpenGL.cpp#L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1545)).
    - `LuaFont:Print` поддерживает те же буквы выравнивания и `s/o/O/n/B/N/S`; `LuaFont:Begin/End` управляют блендингом и кэшированием текста ([`LuaFonts.cpp#L278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L278), [`LuaFonts.cpp#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L572)).
    - `gl.CreateList` сохраняет текущее состояние матриц и компилирует список в `glNewList/glEndList`; при ошибке Lua удаляет список и возвращает 0 ([`LuaOpenGL.cpp#L6660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6660)).
    - `gl.DrawMiniMap` проверяет `drawMode == DRAW_SCREEN` и `minimap->GetSlaveMode()`; `gl.SlaveMiniMap`/`gl.ConfigMiniMap` вызывают методы `CMiniMap`, при `minimap == nullptr` — no-op ([`LuaOpenGL.cpp#L1352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1352), [`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
    - `displayLists`/VBO/VAO реализованы в `LuaOpenGL.cpp`, `LuaVBOImpl.cpp`, `LuaVAOImpl.cpp`; VBO/VAO API имеет собственные методы `Define`/`Upload`/`Attach*`/`Draw*` ([`LuaVBOImpl.cpp#L499`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L499), [`LuaVAOImpl.cpp#L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L94), [`LuaVAOImpl.cpp#L368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L368)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: список Draw-call-in'ов, проверка drawing-enabled, сигнатуры `gl.Text`/`gl.CreateList`/`gl.DrawMiniMap` и удаление функций в `LuaMenu` сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры не запускались в движке; визуальный результат `gl.Text`/шрифтов на вашей сборке не проверялся.
    - Официальные примеры виджетов: [`cont/examples/Widgets/gui_selbuttons.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_selbuttons.lua), [`gui_hilight_unit.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_hilight_unit.lua) (`DOCUMENTED`).

## Связанные материалы

- [Обзор Widgets](index.md) · [Жизненный цикл](lifecycle.md) · [События и ввод](events-and-input.md) · [Производительность](performance.md)
- [HUD и панели](../user-interface/hud.md) · [Мини-карта](../user-interface/minimap.md) · [RmlUi](../user-interface/rmlui.md) · [Масштабирование](../user-interface/scaling-localization.md)
- [Рендеринг](../rendering/index.md) · [Шейдеры](../shaders/index.md)
- [Справочник `gl`](../lua-api/namespaces/gl-01.md) · [LuaFont](../lua-api/namespaces/luafont.md) · [VBO](../lua-api/namespaces/vbo.md) · [VAO](../lua-api/namespaces/vao.md)
- [Урок 05. Первый виджет](../tutorials/05-first-widget.md) · [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)

## Следующий шаг

Изучите [события и ввод](events-and-input.md), чтобы добавить клики и горячие клавиши к нарисованному интерфейсу.

<div class="lesson-nav" markdown>

[← События и ввод](events-and-input.md){ .md-button }

[Далее: Производительность →](performance.md){ .md-button .md-button--primary .lesson-next }

</div>
