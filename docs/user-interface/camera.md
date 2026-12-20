# Камера

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для API, режимов и реализации переходов; примеры не запускались (`PARTIAL`).

Страница описывает режимы камеры Recoil `2026.11.11`, Lua-функции чтения и изменения состояния камеры, примеры переключения режима и фокуса на выбранном юните, а также тряску/смещение камеры.

## Режимы камеры

Контроллеры камеры и их имена (`CameraName`):

- `"ta"` — Overhead ([`OverheadController.h#L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/OverheadController.h#L16));
- `"spring"` — Spring ([`SpringController.h#L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/SpringController.h#L16));
- `"rot"` — RotOverhead ([`RotOverheadController.h#L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/RotOverheadController.h#L15));
- `"ov"` — Overview ([`OverviewController.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/OverviewController.h#L14));
- `"free"` — Free ([`FreeController.h#L13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/FreeController.h#L13));
- `"fps"` — FirstPerson ([`FPSController.h#L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/FPSController.h#L15));
- `"dummy"` ([`DummyController.h#L12`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/DummyController.h#L12)).

Числовые `CameraMode`: `0=fps, 1=ta, 2=spring, 3=rot, 4=free, 5=ov, 6=dummy` ([`Types.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/Types.lua#L70)).

## API Lua (`unsynced` / LuaUI)

Функции камеры зарегистрированы в `LuaUnsyncedCtrl`/`LuaUnsyncedRead` и предназначены для клиентского состояния (LuaUI, unsynced LuaRules/LuaGaia). В synced LuaRules `SetCameraState` возвращает `false`; не используйте камеру как синхронизируемое состояние.

| Функция | Назначение и возврат | Источник |
|---|---|---|
| `Spring.GetCameraNames()` | `table<string, integer>` имя → индекс контроллера | [`LuaUnsyncedRead.cpp#L3154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3154) |
| `Spring.GetCameraState(useTable?)` | `true` (по умолчанию) → таблица `CameraState` с `name` и полями режима; `false` → `name` и дополнительные числа контроллера | [`LuaUnsyncedRead.cpp#L3180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3180) |
| `Spring.SetCameraState(stateTable, transitionTime?, factor?, exponent?)` | Применить состояние; возвращает `true` при успехе, `false` при ошибке (в synced всегда `false`) | [`LuaUnsyncedCtrl.cpp#L1312`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1312) |
| `Spring.SetCameraTarget(x, y, z, transTime?, dirX?, dirY?, dirZ?)` | Навести камеру на точку; `transTime` (по умолчанию `0.5`, отрицательные значения → 0) | [`LuaUnsyncedCtrl.cpp#L1239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1239) |
| `Spring.SetCameraOffset(posX?, posY?, posZ?, tiltX?, tiltY?, tiltZ?)` | Смещение/наклон камеры (например, тряска); по умолчанию `0` | [`LuaUnsyncedCtrl.cpp#L1279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1279) |
| `Spring.GetCameraPosition()` / `GetCameraDirection()` / `GetCameraRotation()` | Позиция (`x,y,z`), направление (`dx,dy,dz`), углы Эйлера в радианах (`x,y,z`) | [`LuaUnsyncedRead.cpp#L3251`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3251), [`LuaUnsyncedRead.cpp#L3265`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3265), [`LuaUnsyncedRead.cpp#L3280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3280) |
| `Spring.GetCameraVectors()` | Таблица с `forward/up/right` и плоскостями фрустума | [`LuaUnsyncedRead.cpp#L3316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3316) |
| `Spring.GetCameraFOV()` | `vFOV, hFOV` (вертикальный и горизонтальный угол обзора) | [`LuaUnsyncedRead.cpp#L3290`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3290) |
| `CameraPositionChanged(x,y,z)` / `CameraRotationChanged(rx,ry,rz)` | Call-in'ы при изменении камеры | [`LuaHandle.cpp#L3807`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3807), [`LuaHandle.cpp#L3830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3830) |
| Dolly-камера | `Spring.RunDollyCamera(runtime)`, `PauseDollyCamera`, `ResumeDollyCamera`, `SetDollyCameraPosition`, `SetDollyCameraCurve` | [`LuaUnsyncedCtrl.cpp#L1340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1340), [`LuaUnsyncedCtrl.cpp#L1435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1435) |

`CameraState` поля (зависят от режима, [`Types.lua#L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/Types.lua#L84)): `name`, `mode`, `fov`, `px/py/pz` (точка на земле в центре), `dx/dy/dz`, `rx/ry/rz` (spring), `angle`/`flipped` (ta), `dist` (spring), `height` (ta), `oldHeight` (rot, только чтение). Для смены режима укажите `name` и поля, согласованные с контроллером; для `free`/`fps` есть дополнительные поля (`GetCameraState(false)` возвращает только `name` и специфичные для режима значения).

**Единицы `transitionTime`.** Комментарий Lua API у `SetCameraState` говорит «in nanoseconds», но реализация `CameraTransitionExpDecay` умножает принятое значение на `1000.0f` и прибавляет к времени в миллисекундах; то есть фактически это **секунды**, как и `transTime` у `SetCameraTarget` (по умолчанию `0.5`). Ориентируйтесь на поведение и проверяйте в своей версии (`VERIFIED_SOURCE` для кода, `PARTIAL` для формулировки документации движка).

**Ограничение synced:** `SetCameraState` возвращает `false` в synced-состоянии ([`LuaUnsyncedCtrl.cpp#L1327`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1327)).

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

    local name = GetCameraMode()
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

**Ограничение:** поля `ta` и `spring` различаются; при смене `name` без нужных полей `SetCameraState` может вернуть `false` или оставить часть параметров по умолчанию. Всегда берите текущую таблицу через `Spring.GetCameraState()` и меняйте только известные поля.

## Пример: фокус на выбранном юните

```lua
function widget:Initialize()
    widget.widgetHandler:AddAction("focus_selected", function()
        local sel = Spring.GetSelectedUnits()
        local unitID = sel[1]
        if not unitID then
            return true
        end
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

`Spring.SetCameraOffset(x, y, z, tiltX, tiltY, tiltZ)` задаёт смещение позиции и наклона камеры; сбрасывайте в `(0,0,0,0,0,0)`, когда эффект закончен ([`LuaUnsyncedCtrl.cpp#L1269`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1269)). Официальный пример тряски — `cont/examples/Widgets/camera_shake.lua` ([`camera_shake.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/camera_shake.lua)). Плавное перемещение камеры — `cont/examples/Widgets/camera_smooth_move.lua`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `SetCameraState` возвращает `false` | Вызов из synced-контекста или неполная/несовместимая таблица состояния | Вызывайте из LuaUI/unsynced; берите `GetCameraState()` и меняйте поля текущего режима |
| Камера «прыгает» вместо плавного перехода | Единицу `transitionTime` приняли за наносекунды или передали 0 | В `2026.11.11` значение фактически в секундах (умножается на 1000 мс); для мгновенного перехода передайте `0` |
| После смены режима часть параметров потеряна | В таблицу не добавлены обязательные поля нового контроллера | Заполните поля (`height`/`angle`/`flipped` для `ta`, `dist/rx/ry/rz` для `spring`) или скопируйте текущее состояние через `GetCameraState()` |
| `Spring.GetCameraState(false)` вернул не таблицу | `useTable=false` возвращает несколько значений (`name`, ...), а не таблицу | Используйте `true` (по умолчанию) или разбирайте несколько возвратов |
| Тряска камеры осталась навсегда | Не сбросили `Spring.SetCameraOffset` в нули | В `Shutdown`/`Update` при затухании вызывайте `SetCameraOffset(0,0,0,0,0,0)` |
| `GetCameraFOV` вернул два значения, а не одно | Функция возвращает `vFOV, hFOV` | Учитывайте оба возврата: `local vfov, hfov = Spring.GetCameraFOV()` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `GetCameraNames` перебирает `camHandler->GetControllers()` и пишет `name -> i`. `GetCameraState` вызывает `camHandler->GetState(camState)` (добавляет `mode` и поля активного контроллера); при `useTable == false` возвращает `name` и специфичные значения в зависимости от `CAMERA_MODE_*` ([`LuaUnsyncedRead.cpp#L3154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3154), [`LuaUnsyncedRead.cpp#L3180`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3180)).
    - `SetCameraState` парсит таблицу `ParseCamStateMap` (только string-ключи; числа и boolean→±1), вызывает `camHandler->SetTransitionParams(factor, exponent)`, `SetState`, `CameraTransition(time)` и возвращает `retval && !synced` ([`LuaUnsyncedCtrl.cpp#L1312`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1312), [`LuaUnsyncedCtrl.cpp#L1318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1318)).
    - `CameraTransition` выбирает функцию по `CamTransitionMode` (по умолчанию `CAMERA_TRANSITION_MODE_EXP_DECAY = 0`); `CameraTransitionExpDecay` вычисляет `timeEnd = timeStart + nsecs * 1000.0f` в миллисекундах, то есть аргумент — секунды; `CameraTransitionTimedSpringDampened` также умножает на `1000.0f * timeFactor` ([`CameraHandler.cpp#L347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CameraHandler.cpp#L347), [`CameraHandler.cpp#L368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CameraHandler.cpp#L368), [`CameraHandler.cpp#L400`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CameraHandler.cpp#L400)).
    - `SetCameraTarget` устанавливает `SetPos`/`SetDir` текущего контроллера и вызывает `CameraTransition(targetPos.w)`; `SetCameraOffset` напрямую пишет `camera->posOffset`/`tiltOffset` ([`LuaUnsyncedCtrl.cpp#L1239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1239), [`LuaUnsyncedCtrl.cpp#L1279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1279)).
    - `Types.lua` содержит аннотации `CameraMode`, `CameraName`, `CameraState`; `GetCameraVectors` возвращает `forward`, `up`, `right`, `topFrustumPlane`, `botFrustumPlane`, `lftFrustumPlane`, `rgtFrustumPlane` ([`LuaUnsyncedRead.cpp#L3316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3316), [`Types.lua#L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/Types.lua#L84)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: имена и числовые значения режимов, возвраты API и реализация переходов сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры не запускались в движке; комментарий Lua API о «наносекундах» расходится с кодом `CameraTransitionExpDecay` (секунды).
    - [`rts/Lua/library/Types.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/Types.lua#L70), [`cont/examples/Widgets/camera_shake.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/examples/Widgets/camera_shake.lua).

## Связанные материалы

- [Обзор UI](index.md) · [Клавиши и ввод](hotkeys-and-input.md) · [События и ввод виджетов](../widgets/events-and-input.md)
- [Справочник unsynced-read](../lua-api/unsynced-read/spring-01.md) · [Справочник unsynced-control](../lua-api/unsynced-control/spring-01.md)
- [Проект 16-custom-widget](../projects/16-custom-widget.md) — чтение камеры и координат

## Следующий шаг

Изучите [панель команд](command-panel.md) и [мини-карту](minimap.md), чтобы связать камеру с игровым интерфейсом.

<div class="lesson-nav" markdown>

[← Клавиши и ввод](hotkeys-and-input.md){ .md-button }

[Далее: Панель команд →](command-panel.md){ .md-button .md-button--primary .lesson-next }

</div>
