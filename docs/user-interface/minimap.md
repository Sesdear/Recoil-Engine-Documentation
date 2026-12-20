# Мини-карта

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для API, режимов и порядка вызова; примеры не запускались (`PARTIAL`).

Страница описывает встроенную мини-карту Recoil `2026.11.11`, её настройки, API для чтения геометрии и рисования, slave-режим для собственной мини-карты и отрисовку в `DrawInMiniMap`.

## Встроенная мини-карта и API

| Функция/конфиг | Назначение | Источник |
|---|---|---|
| `Spring.GetMiniMapGeometry()` | `posX, posY, sizeX, sizeY, minimized, maximized` (пиксели) | [`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094) |
| `Spring.GetMiniMapRotation()` / `Spring.SetMiniMapRotation(rad)` | Текущий/новый угол поворота мини-карты (радианы) | [`LuaUnsyncedRead.cpp#L1121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1121), [`LuaUnsyncedCtrl.cpp#L2258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2258) |
| `Spring.IsAboveMiniMap(x, y)` | Попадание курсора в мини-карту (учитывает `minimized` и `hideInterface`) | [`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214) |
| `Spring.GetMiniMapDualScreen()` | `"left"`/`"right"` при dual-screen, иначе `false` | [`LuaUnsyncedRead.cpp#L1141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1141) |
| `gl.ConfigMiniMap(px, py, sx, sy)` | Задать геометрию мини-карты | [`LuaOpenGL.cpp#L1367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1367) |
| `gl.SlaveMiniMap(bool)` | Включить/выключить slave-режим (движок не рисует мини-карту сам, её рисует Lua через `gl.DrawMiniMap`) | [`LuaOpenGL.cpp#L1352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1352) |
| `gl.DrawMiniMap(defaultTransform?)` | Нарисовать мини-карту; только внутри `DrawScreen` и только в slave-режиме | [`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390) |
| `gl.DrawMiniMapIcons(l,t,r,b,iconSize,allyTeam?,fullView?,highlightSelected?,rotation?)` | Иконки юнитов для прямоугольника карты без самой мини-карты | [`LuaOpenGL.cpp#L1434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1434) |
| Call-in `DrawInMiniMap(xSize, ySize)` | Дополнительная отрисовка поверх содержимого мини-карты (координаты мини-карты) | [`LuaHandle.cpp#L3197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3197) |
| Call-in `DrawInMiniMapBackground(xSize, ySize)` | Отрисовка фона мини-карты | [`LuaHandle.cpp#L3225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3225) |
| `MiniMapGeometry`, `MiniMapRenderToTexture`, `MiniMapRefreshRate`, `MiniMapCanDraw`, `MiniMapCanFlip`, `MiniMapMouseWheel`, `MiniMapFullProxy`, `MiniMapIcons`, `MiniMapUnitSize`, `MiniMapUnitExp`, `SimpleMiniMapColors`, `DualScreenMode`, `DualScreenMiniMapOnLeft`, `DualScreenMiniMapAspectRatio` | Конфигурация движка (`springsettings.cfg`) | [../configuration/engine-config.md](../configuration/engine-config.md), `inventory/engine-config.json` |

**Контекст:** все перечисленные функции `Spring.*`/`gl.*` мини-карты доступны только в unsynced-окружениях (LuaUI, unsynced LuaRules, LuaGaia), в synced `LuaRules` их нет. Координаты `GetMiniMapGeometry` — пиксели области вида (как и `gl`, начало в левом нижнем углу); `IsAboveMiniMap(x, y)` принимает координаты LuaUI-мыши (из `IsAbove`/`MousePress`/`GetMouseState`) и сам учитывает `viewPosY`.

## Slave-режим: собственная мини-карта

Чтобы полностью рисовать мини-карту виджетом:

```lua
function widget:Initialize()
    gl.SlaveMiniMap(true)
    gl.ConfigMiniMap(10, 10, 220, 220) -- x, y, width, height в пикселях
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local mx, my, sx, sy, minimized = Spring.GetMiniMapGeometry()
    if minimized or sx <= 0 or sy <= 0 then
        return
    end
    gl.DrawMiniMap()
end

function widget:Shutdown()
    gl.SlaveMiniMap(false)
end
```

**Проверки из исходника:**

- `gl.DrawMiniMap()` выбрасывает Lua-ошибку, если вызван не в `DrawScreen` или если мини-карта не в slave-режиме ([`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
- `gl.ConfigMiniMap` меняет геометрию встроенной мини-карты; `Spring.GetMiniMapGeometry()` возвращает её текущую позицию/размер и флаги ([`LuaOpenGL.cpp#L1367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1367), [`LuaUnsyncedRead.cpp#L1094`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1094)).
- В `LuaMenu` функции `gl.DrawMiniMap`, `gl.SlaveMiniMap`, `gl.ConfigMiniMap` удалены (`PUSHNIL`); в `LuaIntro` они также удалены ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136), [`LuaIntro.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L123)).

## Отрисовка в `DrawInMiniMap`

`DrawInMiniMap(xSize, ySize)` вызывается движком при отрисовке мини-карты; получите размеры `xSize, ySize` и рисуйте в локальных координатах мини-карты. `gl` доступен внутри этого call-in ([`LuaHandle.cpp#L3203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3203)).

```lua
function widget:DrawInMiniMap(sx, sy)
    -- пример: отметка центра карты в координатах мини-карты
    local mapX = Game.mapSizeX
    local mapZ = Game.mapSizeZ
    if mapX <= 0 or mapZ <= 0 then
        return
    end
    local cx, cy = sx * 0.5, sy * 0.5
    gl.Color(1, 1, 0, 0.8)
    gl.Rect(cx - 2, cy - 2, cx + 2, cy + 2)
end
```

В `LuaHandle` аргументы `DrawInMiniMap`/`DrawInMiniMapBackground` — `minimap->GetSizeX()/GetSizeY()`; `widgets.lua` пробрасывает их как `w:DrawInMiniMap(xSize, ySize)` ([`LuaHandle.cpp#L3212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3212), [`widgets.lua#L1414`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1414)).

## Иконки без мини-карты

`gl.DrawMiniMapIcons(left, top, right, bottom, iconSize, allyTeam?, fullView?, highlightSelected?, rotation?)` пригодится для кастомной панели/радара. Функция рисует иконки юнитов для прямоугольника карты в elmos (левый-верхний угол = `left, top`, правый-нижний = `right, bottom`).

- Требуется `left < right` и `top < bottom`.
- Для другого `allyTeam` или `fullView=true` нужен full-read handle, иначе Lua-ошибка ([`LuaOpenGL.cpp#L1455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1455), [`LuaOpenGL.cpp#L1470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1470)).
- Для замены мини-карты передавайте `rotation = Spring.GetMiniMapRotation()`.

## Клики по мини-карте

- Встроенная мини-карта сама обрабатывает клики (проксирование, приказы, `MiniMapCanDraw`, `MiniMapFullProxy`); параметры — в `springsettings.cfg` (см. [../configuration/engine-config.md](../configuration/engine-config.md)).
- Для собственной мини-карты проверяйте `Spring.IsAboveMiniMap(x, y)` в `IsAbove`/`MousePress`; функция уже проверяет `minimized` и `hideInterface` и переводит координаты с учётом `viewPosX/viewPosY`.
- `Spring.SetMiniMapRotation(angle)` и `gl.SlaveMiniMap`/`gl.ConfigMiniMap` доступны только в LuaUI (unsynced); в synced LuaRules их нет.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `gl.DrawMiniMap()` выбрасывает ошибку `can only be used if the minimap is in slave mode` | Не вызван `gl.SlaveMiniMap(true)` | Включите slave-режим в `Initialize` и сбрасывайте в `Shutdown` |
| `gl.DrawMiniMap()` выбрасывает ошибку `DrawScreenItems()` | Вызов не из `DrawScreen` | Перенесите вызов в `DrawScreen` |
| После удаления виджета мини-карта пропала | Забыт `gl.SlaveMiniMap(false)` в `Shutdown` | Вызывайте `gl.SlaveMiniMap(false)` при выгрузке |
| Мини-карта в `LuaMenu` не работает | `gl.SlaveMiniMap`/`gl.ConfigMiniMap`/`gl.DrawMiniMap` удалены в меню | Используйте их только в LuaUI |
| `DrawInMiniMap` рисует не в том месте | Используются `vsx/vsy` экрана вместо `xSize/ySize` мини-карты | Рисуйте в локальных координатах `sx, sy`, переданных в call-in |
| Клики по своей мини-карте не обрабатываются | Не проверяется `IsAboveMiniMap` или не учтён `minimized` | Используйте `Spring.IsAboveMiniMap(x, y)` в `IsAbove`/`MousePress` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `Spring.GetMiniMapGeometry` возвращает `minimap->GetPosX/GetPosY/GetSizeX/GetSizeY` и флаги `GetMinimized/GetMaximized`; `GetMiniMapRotation` — `minimap->GetRotation()` ([`LuaUnsyncedRead.cpp#L1105`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1105), [`LuaUnsyncedRead.cpp#L1126`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1126)).
    - `Spring.IsAboveMiniMap(x, y)` прибавляет `viewPosX/viewPosY` к Lua-координатам и сравнивает с `minimap->GetPos*`/`Size*`; если мини-карта свёрнута или `game->hideInterface`, возвращает `false` ([`LuaUnsyncedRead.cpp#L1214`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1214)).
    - `LuaOpenGL::SlaveMiniMap`/`ConfigMiniMap` вызывают `CMiniMap::SetSlaveMode`/`SetGeometry` (при `minimap == nullptr` — no-op); `DrawMiniMap` проверяет `CheckDrawingEnabled`, `drawMode == DRAW_SCREEN` и `GetSlaveMode()`, затем при `defaultTransform=true` делает `glScalef(viewSizeX, viewSizeY, 1)` и `minimap->DrawForReal` ([`LuaOpenGL.cpp#L1352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1352), [`LuaOpenGL.cpp#L1367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1367), [`LuaOpenGL.cpp#L1390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1390)).
    - `LuaOpenGL::DrawMiniMapIcons` проверяет `left < right`, `top < bottom`, права чтения (`fullRead` при другом `allyTeam`/`fullView`), затем вызывает `minimap->DrawIcons` ([`LuaOpenGL.cpp#L1434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1434)).
    - `CLuaHandle::DrawInMiniMap` и `DrawInMiniMapBackground` передают `xSize = minimap->GetSizeX()`, `ySize = minimap->GetSizeY()` и включают drawing на время вызова ([`LuaHandle.cpp#L3197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3197), [`LuaHandle.cpp#L3212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3212), [`LuaHandle.cpp#L3225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3225)).
    - `LuaMenu` и `LuaIntro` удаляют мини-карточные `gl`-функции через `PUSHNIL` ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136), [`LuaIntro.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L123)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: API мини-карты, slave-режим и проверки в `LuaOpenGL.cpp`/`LuaUnsyncedRead.cpp` сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры не запускались в движке; параметры `springsettings.cfg` см. в `inventory/engine-config.json`.
    - [`cont/examples/Widgets/minimap_follow_cam.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/minimap_follow_cam.lua) — официальный пример работы с `GetMiniMapGeometry` (`DOCUMENTED`).

## Связанные материалы

- [Обзор UI](index.md) · [HUD](hud.md) · [Рисование виджетов](../widgets/drawing.md) · [События и ввод](../widgets/events-and-input.md)
- [Справочник `gl-01`](../lua-api/namespaces/gl-01.md) · [Справочник unsynced-read](../lua-api/unsynced-read/spring-02.md)
- [Конфигурация движка](../configuration/engine-config.md) · [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)

## Следующий шаг

Перейдите к [выделению юнитов](unit-selection.md) и [подсказкам](tooltips-context-menus.md), чтобы добавить взаимодействие с мини-картой и юнитами.

<div class="lesson-nav" markdown>

[← HUD](hud.md){ .md-button }

[Далее: Выделение юнитов →](unit-selection.md){ .md-button .md-button--primary .lesson-next }

</div>
