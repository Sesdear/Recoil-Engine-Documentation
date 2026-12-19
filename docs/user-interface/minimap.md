# Мини-карта

**Статус:** `VERIFIED_SOURCE` для API, режимов и порядка вызова; примеры не запускались (`PARTIAL`).

## Встроенная мини-карта и API

| Функция/конфиг | Назначение | Источник |
|---|---|---|
| `Spring.GetMiniMapGeometry()` | `posX, posY, sizeX, sizeY, minimized, maximized` (пиксели, `VERIFIED_SOURCE`) | [`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094) |
| `Spring.GetMiniMapRotation()` / `Spring.SetMiniMapRotation(rad)` | Текущий/новый угол поворота мини-карты (радианы) | [`LuaUnsyncedRead.cpp#L1121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1121), [`LuaUnsyncedCtrl.cpp#L2258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2258) |
| `Spring.IsAboveMiniMap(x, y)` | Попадание курсора в мини-карту (учитывает `minimized` и `hideInterface`) | [`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214) |
| `Spring.GetMiniMapDualScreen()` | `"left"`/`"right"` при dual-screen, иначе `false` | [`LuaUnsyncedRead.cpp#L1141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1141) |
| `gl.ConfigMiniMap(px, py, sx, sy)` | Задать геометрию мини-карты | [`LuaOpenGL.cpp#L1367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1367) |
| `gl.SlaveMiniMap(bool)` | Включить/выключить slave-режим (движок не рисует мини-карту сам, её рисует Lua через `gl.DrawMiniMap`) | [`LuaOpenGL.cpp#L1352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1352) |
| `gl.DrawMiniMap(defaultTransform?)` | Нарисовать мини-карту; только внутри `DrawScreen` и только в slave-режиме | [`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390) |
| `gl.DrawMiniMapIcons(l,t,r,b,iconSize,allyTeam?,fullView?,highlightSelected?,rotation?)` | Иконки юнитов для прямоугольника карты без самой мини-карты | [`LuaOpenGL.cpp#L1434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1434) |
| Call-in `DrawInMiniMap(xSize, ySize)` | Дополнительная отрисовка поверх содержимого мини-карты (контекст координат мини-карты) | [`LuaHandle.cpp#L3197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3197) |
| Call-in `DrawInMiniMapBackground(xSize, ySize)` | Отрисовка фона мини-карты | [`LuaHandle.cpp#L3225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3225) |
| `MiniMapGeometry`, `MiniMapRenderToTexture`, `MiniMapRefreshRate`, `MiniMapCanDraw`, `MiniMapCanFlip`, `MiniMapMouseWheel`, `MiniMapFullProxy`, `MiniMapIcons`, `MiniMapUnitSize`, `MiniMapUnitExp`, `SimpleMiniMapColors`, `DualScreenMode`, `DualScreenMiniMapOnLeft`, `DualScreenMiniMapAspectRatio` | Конфигурация движка (`springsettings.cfg`) | [`docs/configuration/engine-config.md`](../configuration/engine-config.md), `inventory/engine-config.json` |

## Slave-режим: собственная мини-карта

Чтобы полностью рисовать мини-карту виджетом:

```lua
function widget:Initialize()
    gl.SlaveMiniMap(true)
    gl.ConfigMiniMap(10, 10, 220, 220) -- x, y, width, height в пикселях
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then return end
    local mx, my, sx, sy = Spring.GetMiniMapGeometry()
    if mx + sx <= 0 or my + sy <= 0 then return end -- minimized/скрыта
    gl.DrawMiniMap()
end

function widget:Shutdown()
    gl.SlaveMiniMap(false)
end
```

Проверки из исходника:
- `gl.DrawMiniMap()` бросает Lua-ошибку, если вызван не в `DrawScreen` или если мини-карта не в slave-режиме ([`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
- `gl.ConfigMiniMap` меняет геометрию встроенной мини-карты; `Spring.GetMiniMapGeometry()` возвращает её текущие позицию/размер и флаги ([`LuaOpenGL.cpp#L1367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1367), [`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094)).
- В `LuaMenu` функции `gl.DrawMiniMap`, `gl.SlaveMiniMap`, `gl.ConfigMiniMap` удалены (`PUSHNIL`) ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)); в `LuaIntro` они также удалены ([`LuaIntro.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L123)).

## Отрисовка в `DrawInMiniMap`

`DrawInMiniMap(xSize, ySize)` вызывается движком при отрисовке мини-карты; получите размеры `xSize, ySize` и рисуйте в локальных координатах мини-карты. `gl` доступен внутри этого call-in ([`LuaHandle.cpp#L3203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3203)).

```lua
function widget:DrawInMiniMap(sx, sy)
    -- пример: рамка и отметка центра карты в координатах мини-карты
    local mapX = Game.mapSizeX
    local mapZ = Game.mapSizeZ
    if mapX <= 0 or mapZ <= 0 then return end
    local cx, cy = sx * 0.5, sy * 0.5
    gl.Color(1, 1, 0, 0.8)
    gl.Rect(cx - 2, cy - 2, cx + 2, cy + 2)
end
```

Примечание: в `LuaHandle` аргументы `DrawInMiniMap`/`DrawInMiniMapBackground` — `minimap->GetSizeX()/GetSizeY()`; `widgets.lua` пробрасывает их как `w:DrawInMiniMap(xSize, ySize)` ([`LuaHandle.cpp#L3212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3212), [`widgets.lua#L1414`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1414)).

## Иконки без мини-карты

`gl.DrawMiniMapIcons(left, top, right, bottom, iconSize, allyTeam?, fullView?, highlightSelected?, rotation?)` пригодится для кастомной панели/радара: рисует иконки юнитов для прямоугольника карты в elmos (левый-верхний угол = `left, top`, правый-нижний = `right, bottom`; требуется `left < right` и `top < bottom`). Для другого `allyTeam` или `fullView=true` нужен full-read handle, иначе Lua-ошибка ([`LuaOpenGL.cpp#L1455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1455), [`LuaOpenGL.cpp#L1470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1470)). Для замены мини-карты передавайте `rotation = Spring.GetMiniMapRotation()`.

## Клики по мини-карте

- Встроенная мини-карта сама обрабатывает клики (проксирование, приказы, `MiniMapCanDraw`, `MiniMapFullProxy`); параметры — в `springsettings.cfg` (`../configuration/engine-config.md`).
- Для собственной мини-карты проверяйте `Spring.IsAboveMiniMap(x, y)` в `IsAbove`/`MousePress`; функция уже проверяет `minimized` и `hideInterface` и переводит координаты с учётом `viewPosX/viewPosY` ([`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214)).
- `Spring.SetMiniMapRotation(angle)` и `gl.SlaveMiniMap`/`gl.ConfigMiniMap` доступны только в LuaUI (unsynced); в synced LuaRules их нет.

## Типичные ошибки

- `gl.DrawMiniMap()` вне `DrawScreen` или без `gl.SlaveMiniMap(true)` — Lua-ошибка.
- Забыт `gl.SlaveMiniMap(false)` при `Shutdown` — после удаления виджета мини-карта может остаться в slave-режиме до перезагрузки LuaUI.
- Ожидание `gl.DrawMiniMap` в `LuaMenu`/`LuaIntro` — функция удалена.
- Координаты `DrawInMiniMap` — локальные размеры мини-карты, а не экранные пиксели; не путайте с `DrawScreen`.

## Ссылки

- [hud.md](hud.md) · [../widgets/drawing.md](../widgets/drawing.md) · [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md)
- [`LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1352) · [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094)
