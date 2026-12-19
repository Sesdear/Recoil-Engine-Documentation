# Рисование виджетов (Lua OpenGL)

**Статус:** `VERIFIED_SOURCE` (по `rts/Lua/LuaOpenGL.cpp`, `LuaFonts.cpp`, `LuaVBOImpl.cpp`, `LuaVAOImpl.cpp`, `LuaHandle.cpp`). Примеры не запускались в движке.

Виджеты рисуют через глобальную таблицу `gl` (и константы `GL.*`) в Draw-callin'ах. Вызов `gl.*` вне Draw-callin'а приводит к ошибке `OpenGL calls can only be used in Draw() call-ins` ([`LuaFonts.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L95), `CheckDrawingEnabled` в `LuaOpenGL.cpp`). Движок включает флаг рисования на время Draw-call-in'ов: `DrawWorld`, `DrawWorldPreUnit`, `DrawGenesis`, `DrawScreen`, `DrawScreenEffects`, `DrawScreenPost`, `DrawInMiniMap` и др. ([`LuaHandle.cpp#L2885`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2885), [`LuaHandle.cpp#L3109`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109)).

Полный справочник функций и констант: [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md), [../lua-api/namespaces/gl-02.md](../lua-api/namespaces/gl-02.md), [../lua-api/namespaces/gl-03.md](../lua-api/namespaces/gl-03.md), [../lua-api/namespaces/luafont.md](../lua-api/namespaces/luafont.md), [../lua-api/namespaces/vbo.md](../lua-api/namespaces/vbo.md), [../lua-api/namespaces/vao.md](../lua-api/namespaces/vao.md). Обзор рендера — [../rendering/index.md](../rendering/index.md).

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

Порядок вызова Draw-call-in'ов в legacy `widgets.lua` — обратный списку (`ripairs`): виджеты с большим `layer` вызываются **раньше**, с меньшим — позже (позже нарисованное перекрывает более раннее) ([`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282), [`widgets.lua#L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1295)). В `LuaHandler` тот же принцип для Draw-префикса: `CreateHookFunc` использует `rev_iter` для имён, начинающихся с `Draw` ([`handler.lua#L956`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L956)).

## Базовые примитивы

| API | Сигнатура/назначение | Ссылка |
|---|---|---|
| `gl.Color` | `gl.Color(r,g,b[,a])`, `gl.Color({r,g,b,a})`; задаёт текущий цвет | [`LuaOpenGL.cpp#L3142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3142) |
| `gl.BeginEnd` | `gl.BeginEnd(GL.QUADS, function() gl.Vertex(...) end, ...)` | [`LuaOpenGL.cpp#L2547`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2547) |
| `gl.Shape` | `gl.Shape(GL.TRIANGLES, {{v={x,y,z}, c={r,g,b,a}, t={u,v}, n={x,y,z}}, ...})` | [`LuaOpenGL.cpp#L2501`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2501), поля вершин — [`LuaOpenGL.cpp#L2380`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2380) |
| `gl.Rect` / `gl.TexRect` | Прямоугольник/текстурированный прямоугольник; `TexRect` поддерживает `s,t` координаты | [`LuaOpenGL.cpp#L2988`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2988), [`LuaOpenGL.cpp#L3007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3007) |
| `gl.Texture` | Включить/выключить текстуру, загрузить/привязать текстуру | [`LuaOpenGL.cpp#L4199`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4199) |
| `gl.Text` | `gl.Text(text, x, y[, size, options])`; `options` — комбинация `c/r` (гориз.), `a/t/v/x/b/d` (верт.), `o/O/s` (outline/shadow), `n` (без округления) | [`LuaOpenGL.cpp#L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1545), [`LuaOpenGL.cpp#L1565`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1565) |
| `gl.GetTextWidth/Height` | Метрики текста текущего шрифта | [`LuaOpenGL.cpp#L1628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1628), [`LuaOpenGL.cpp#L1643`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1643) |
| `gl.RenderToTexture` | Рендер в текстуру/FBO | [`LuaOpenGL.cpp#L4713`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4713) |

`gl.Texture` и `gl.LoadFont`/`LuaFont` работают с собственными текстурами/шрифтами; для текста с загруженным шрифтом используйте `font:Print(...)`/`font:Begin()`/`font:End()` (см. [../lua-api/namespaces/luafont.md](../lua-api/namespaces/luafont.md)):

```lua
function widget:Initialize()
    widget.font = gl.LoadFont("fonts/FreeSansBold.otf", 16, 2, 15.0)
end

function widget:DrawScreen()
    local vsx, vsy = Spring.GetViewGeometry()
    widget.font:Begin()
    widget.font:SetTextColor({1, 1, 1, 0.95})
    widget.font:Print("HUD", vsx * 0.5, vsy - 24, 16, "cs")
    widget.font:End()
end

function widget:Shutdown()
    if widget.font then
        gl.DeleteFont(widget.font)
    end
end
```

Проверка сигнатур: `gl.LoadFont(fontFile, size?, outlineWidth?, outlineWeight?)` возвращает `LuaFont` ([`LuaFonts.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L195)); `LuaFont:Print(text, x, y, size?, options?)` рисует в экранных координатах ([`LuaFonts.cpp#L278`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L278)). Шрифт грузится вне Draw-callin'а, но использовать его для рисования можно только внутри Draw.

## Состояние, матрицы и отсечение

- Матрицы: `gl.PushMatrix()`, `gl.PopMatrix()`, `gl.Translate(x,y,z)`, `gl.Scale(x,y,z)`, `gl.Rotate(angle,x,y,z)`, `gl.LoadIdentity()`, `gl.GetMatrixData(type[, index])` ([`LuaOpenGL.cpp#L6119`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6119), [`LuaOpenGL.cpp#L5684`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L5684), [`LuaOpenGL.cpp#L6218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6218)).
- Смешивание: `gl.Blending(true/false/"alpha"/"add"/"modulate"/...)`, `gl.BlendFunc(src, dst)` ([`LuaOpenGL.cpp#L3613`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3613)).
- Глубина: `gl.DepthTest(false)` для 2D HUD; `gl.DepthTest(GL.LEQUAL)` при 3D ([`LuaOpenGL.cpp#L3453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3453)).
- Отсечение/вьюпорт: `gl.Scissor(x, y, w, h)` / `gl.Scissor(false)` — координаты учитывают `viewPosX/viewPosY` ([`LuaOpenGL.cpp#L3336`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3336)); `gl.Viewport(x,y,w,h)` ([`LuaOpenGL.cpp#L3377`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3377)).
- В legacy `widgets.lua` при `SAFEDRAW=true` вокруг Draw-вызовов оборачивается `gl.PushAttrib(GL.ALL_ATTRIB_BITS)`/`gl.PopAttrib()`, но по умолчанию `SAFEDRAW=false` (`cont/LuaUI/widgets.lua`), поэтому состояние GL нужно восстанавливать самостоятельно ([`widgets.lua#L646`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L646), [`config.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L14)).

## Display lists и кэширование геометрии

`gl.CreateList(func, ...)` компилирует вызовы GL в display list и возвращает `listID` (0 при ошибке); `gl.CallList(listID)` вызывает его; `gl.DeleteList(listID)` удаляет ([`LuaOpenGL.cpp#L6660`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6660), [`LuaOpenGL.cpp#L6713`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6713), [`LuaOpenGL.cpp#L6737`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L6737)). Кэш нужно пересоздавать при `ViewResize`/`FontsChanged` и удалять в `Shutdown`. Официальный пример использования: `gui_hilight_unit.lua` ([`cont/examples/Widgets/gui_hilight_unit.lua#L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_hilight_unit.lua#L135)).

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

## Мини-карта и `DrawInMiniMap`

- `gl.SlaveMiniMap(true)` переключает мини-карту в slave-режим; иначе `gl.DrawMiniMap` выдаёт ошибку `can only be used if the minimap is in slave mode` ([`LuaOpenGL.cpp#L1352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1352), [`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
- `gl.ConfigMiniMap(px, py, sx, sy)` задаёт геометрию мини-карты в пикселях ([`LuaOpenGL.cpp#L1367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1367)).
- `gl.DrawMiniMap(defaultTransform?)` можно вызывать только внутри `DrawScreen` (сообщение об ошибке упоминает `DrawScreenItems`) ([`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
- `gl.DrawMiniMapIcons(left, top, right, bottom, iconSize, allyTeam?, fullView?, highlightSelected?, rotation?)` рисует иконки юнитов для прямоугольника в мировых координатах без самой мини-карты; для чужого `allyTeam`/`fullView` требуется full-read handle ([`LuaOpenGL.cpp#L1434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1434), [`LuaOpenGL.cpp#L1455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1455)).
- Подробная интеграция: [../user-interface/minimap.md](../user-interface/minimap.md).

## Мир и модели

`gl.Unit(unitID, ...)`, `gl.UnitShape(unitDefID, teamID, ...)`, `gl.UnitRaw(...)`, `gl.UnitPiece(...)`, `gl.Feature(...)`, `gl.FeatureShape(...)`, `gl.DrawGroundCircle/Quad(...)` позволяют рисовать юнитов/фичи/маркеры в мире; сигнатуры зависят от версии и описаны в [`LuaOpenGL.cpp#L1847`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1847) и [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md). `gl.UnitRaw` не применяет трансформацию и по умолчанию не вызывает `DrawUnit` (защита от рекурсии) ([`LuaOpenGL.cpp#L1856`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1856)). В `LuaMenu` и `LuaIntro` часть этих функций удалена (`PUSHNIL` в `RemoveSomeOpenGLFunctions`) ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).

## Современный путь: VBO/VAO и шейдеры

Для массовой геометрии используйте GPU-буферы: `gl.GetVBO(target, dynamic)`, `vbo:Define(count, attrs)`, `vbo:Upload(data)`, `gl.GetVAO()`, `vao:AttachVertexBuffer/AttachInstanceBuffer/AttachIndexBuffer`, `vao:DrawArrays/DrawElements`, `gl.CreateShader(spec)`, `gl.UseShader(id)` ([`LuaVBOImpl.cpp#L499`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVBOImpl.cpp#L499), [`LuaVAOImpl.cpp#L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L94), [`LuaVAOImpl.cpp#L368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVAOImpl.cpp#L368), [`LuaShaders.cpp#L624`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaShaders.cpp#L624)). Пошаговый пример с определением атрибутов и загрузкой данных — в [../rendering/index.md](../rendering/index.md) и исходном руководстве [`doc/site/content/docs/guides/rendering/lua-vbo-vao/_index.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/rendering/lua-vbo-vao/_index.md). Для UI на VBO/VAO нужен собственный шейдер и `gl.UseShader`; мировой рендер с UBO описан в [`making-shaders.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/rendering/making-shaders.md).

## Производительность и ограничения

- Не создавайте display list/VBO/шрифт каждый кадр — кэшируйте; пересоздавайте по `ViewResize`/`FontsChanged`.
- `gl.Text`/`gl.LoadFont` с большим количеством строк дороги; используйте `font:Begin()/End()` и кэшируйте строки/метрики.
- В legacy `widgets.lua` `DrawScreen` вызывается для всех виджетов; отключайте отрисовку при `Spring.IsGUIHidden()` или скрытии интерфейса.
- `gl.DrawMiniMap` требует `gl.SlaveMiniMap(true)` и вызова из `DrawScreen`; в `LuaMenu` эти функции удалены.
- Не полагайтесь на `gl.Text` цвет без `gl.Color`: с Recoil текст подчиняется текущему GL color state (см. миграцию [`migrating-from-spring.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/migrating-from-spring.md)).

## Ссылки

- [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md) · [gl-02.md](../lua-api/namespaces/gl-02.md) · [gl-03.md](../lua-api/namespaces/gl-03.md)
- [../rendering/index.md](../rendering/index.md) · [../user-interface/hud.md](../user-interface/hud.md)
- [`cont/examples/Widgets/gui_selbuttons.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_selbuttons.lua), [`gui_hilight_unit.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/gui_hilight_unit.lua) — официальные примеры виджетов.
