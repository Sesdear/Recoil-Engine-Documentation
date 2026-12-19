# Камера

**Статус:** `VERIFIED_SOURCE` для API и режимов; примеры не запускались (`PARTIAL`).

## Режимы камеры

Контроллеры камеры и их имена (`CameraName`): `"ta"` (Overhead), `"spring"` (Spring), `"rot"` (RotOverhead), `"ov"` (Overview), `"free"` (Free), `"fps"` (FirstPerson), `"dummy"` ([`OverheadController.h#L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/OverheadController.h#L16), [`SpringController.h#L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/SpringController.h#L16), [`RotOverheadController.h#L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/RotOverheadController.h#L15), [`FreeController.h#L13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/FreeController.h#L13), [`FPSController.h#L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/FPSController.h#L15), [`DummyController.h#L12`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/DummyController.h#L12)). Числовые `CameraMode`: `0=fps, 1=ta, 2=spring, 3=rot, 4=free, 5=ov, 6=dummy` ([`Types.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/Types.lua#L70)).

## API LuaUI (unsynced)

| Функция | Назначение | Источник |
|---|---|---|
| `Spring.GetCameraNames()` | `table<string, integer>` имя → индекс контроллера | [`LuaUnsyncedRead.cpp#L3154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3154) |
| `Spring.GetCameraState(useTable?)` | `true` (по умолчанию) → таблица `CameraState` с `name` и полями режима; `false` → `name` и дополнительные числа контроллера | [`LuaUnsyncedRead.cpp#L3180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3180) |
| `Spring.SetCameraState(stateTable, transitionTime?, factor?, exponent?)` | Применить состояние; возвращает `true/false` (в synced всегда `false`) | [`LuaUnsyncedCtrl.cpp#L1312`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1312) |
| `Spring.SetCameraTarget(x, y, z, transTime?, dirX?, dirY?, dirZ?)` | Навести камеру на точку; `transTime` (по умолчанию `0.5`, отрицательные значения → 0) | [`LuaUnsyncedCtrl.cpp#L1239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1239) |
| `Spring.SetCameraOffset(posX?, posY?, posZ?, tiltX?, tiltY?, tiltZ?)` | Смещение/наклон камеры (например, тряска) | [`LuaUnsyncedCtrl.cpp#L1279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1279) |
| `Spring.GetCameraPosition/Direction/Rotation` | Позиция (`x,y,z`), направление (`dx,dy,dz`), углы Эйлера в радианах (`x,y,z`) | [`LuaUnsyncedRead.cpp#L3251`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3251), [`LuaUnsyncedRead.cpp#L3265`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3265), [`LuaUnsyncedRead.cpp#L3280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3280) |
| `Spring.GetCameraVectors()` | Таблица с `forward/up/right` и плоскостями фрустума | [`LuaUnsyncedRead.cpp#L3316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3316) |
| `Spring.GetCameraFOV()` | Угол обзора | [`LuaUnsyncedRead.cpp#L3290`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3290) |
| `CameraPositionChanged(x,y,z)` / `CameraRotationChanged(rx,ry,rz)` | Call-in'ы при изменении камеры | [`LuaHandle.cpp#L3807`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3807), [`LuaHandle.cpp#L3830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3830) |
| Dolly-камера | `Spring.RunDollyCamera(runtime)`, `Pause/ResumeDollyCamera`, `SetDollyCamera*` | [`LuaUnsyncedCtrl.cpp#L1340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1340), [`LuaUnsyncedCtrl.cpp#L1435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1435) |

`CameraState` поля (зависят от режима, [`Types.lua#L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/Types.lua#L84)): `name`, `mode`, `fov`, `px/py/pz` (точка на земле в центре), `dx/dy/dz`, `rx/ry/rz` (spring), `angle`/`flipped` (ta), `dist` (spring), `height` (ta), `oldHeight` (rot, только чтение). Для смены режима укажите `name` и поля, согласованные с контроллером; для `free`/`fps` есть дополнительные поля (см. `GetCameraState(false)`).

> `SetCameraState` не работает из synced-контекста: функция возвращает `false` в synced ([`LuaUnsyncedCtrl.cpp#L1327`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1327)). Документация параметра `transitionTime` в `SetCameraState` говорит о наносекундах, а `SetCameraTarget` — о длительности перехода (по умолчанию `0.5`); проверяйте фактическую единицу в вашей версии (`PARTIAL`).

## Пример: переключение и плавное наведение

```lua
local function GetCameraMode()
    local state = Spring.GetCameraState()
    return state.name, state
end

function widget:KeyPress(key, mods)
    if key ~= Spring.GetKeyCode("c") or mods.ctrl then
        return false
    end
    local name, state = GetCameraMode()
    if name == "spring" then
        local st = Spring.GetCameraState()
        st.name = "ta"
        st.angle = 0.6
        st.height = 1200
        st.flipped = 1
        Spring.SetCameraState(st, 0.5)
    else
        local st = Spring.GetCameraState()
        st.name = "spring"
        st.rx = st.rx or 0.6
        st.ry = st.ry or 0
        st.rz = st.rz or 0
        st.dist = st.dist or 1200
        Spring.SetCameraState(st, 0.5)
    end
    return true
end
```

**Ограничение:** поля `ta` и `spring` различаются; при смене `name` без нужных полей `SetCameraState` может вернуть `false` или оставить часть параметров по умолчанию. Всегда берите текущую таблицу через `Spring.GetCameraState()` и меняйте только известные поля (`VERIFIED_SOURCE`: `ParseCamStateMap` читает таблицу состояния, см. [`LuaUnsyncedCtrl.cpp#L1318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1318)).

## Пример: фокус на выбранном юните

```lua
function widget:Initialize()
    widget.widgetHandler:AddAction("focus_selected", function()
        local sel = Spring.GetSelectedUnits()
        local unitID = sel[1]
        if not unitID then return true end
        local x, y, z = Spring.GetUnitPosition(unitID)
        if x then
            Spring.SetCameraTarget(x, y, z, 0.35)
        end
        return true
    end, nil, "p")
    Spring.SendCommands("bind Any+f focus_selected")
end
```

`Spring.SetCameraTarget` задаёт точку и направление; время перехода `transTime` по умолчанию `0.5` ([`LuaUnsyncedCtrl.cpp#L1228`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1228)).

## Тряска камеры и смещения

`Spring.SetCameraOffset(x, y, z, tiltX, tiltY, tiltZ)` задаёт смещение позиции и наклона камеры; сбрасывайте в `(0,0,0,0,0,0)`, когда эффект закончен ([`LuaUnsyncedCtrl.cpp#L1269`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1269)). Официальный пример тряски — `cont/examples/Widgets/camera_shake.lua` ([`camera_shake.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/camera_shake.lua)).

## Ссылки

- [../widgets/events-and-input.md](../widgets/events-and-input.md) · [hotkeys-and-input.md](hotkeys-and-input.md)
- [../lua-api/unsynced-read/spring-01.md](../lua-api/unsynced-read/spring-01.md) · [../lua-api/unsynced-control/spring-01.md](../lua-api/unsynced-control/spring-01.md)
- [`rts/Lua/library/Types.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/Types.lua#L70)
