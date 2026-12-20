# Камеры и управление обзором

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `Game/Camera*`, `CameraHandler.*`, `LuaUnsyncedRead/Ctrl.cpp`.

Страница описывает типы камер Recoil, контроллеры (`fps`, `ta`, `spring`, `rot`, `free`, `ov`, `dolly`), их настройки и Lua API для чтения/управления камерой. Полезна для создания катсцен, кнопок обзора и виджетов, реагирующих на движение камеры.

## Практический пример

```lua
-- Плавно перейти в spring-камеру с заданным состоянием
local state = Spring.GetCameraState() -- таблица с name/px/py/pz/dx/dy/dz/fov + rx/ry/rz/dist
state.mode = Spring.GetCameraNames().spring -- переключение на spring (2); строка name игнорируется
state.rx = math.rad(55)
state.ry = math.rad(30)
state.rz = 0
state.dist = 300
Spring.SetCameraState(state, 0.5) -- ~0.5 секунды (CameraTransition трактует значение как секунды)

-- Навести камеру на юнит
local unitID = Spring.GetSelectedUnits()[1]
if unitID then
    local x, y, z = Spring.GetUnitPosition(unitID)
    Spring.SetCameraTarget(x, y, z, 0.3)
end

-- Сохранить/восстановить состояние свободной камеры
local saved = Spring.GetCameraState() -- при free: name + rx,ry,rz,vx,vy,vz,avx,avy,avz
-- ... переключение ...
Spring.SetCameraState(saved, 0)
```

Проверка: `Spring.GetCameraState().name` должен показать выбранный режим; плавный переход длится указанное время; `Spring.GetCameraPosition()`/`GetCameraDirection()` возвращают обновлённые значения.

## Типы камер (`CCamera::CAMTYPE`)

`CCamera` — низкоуровневая камера с view/proj матрицами и фрустумом. В движке есть несколько экземпляров (`CCameraHandler::GetCamera(type)`):

| `CAMTYPE_*` | Назначение |
| --- | --- |
| `CAMTYPE_PLAYER=0` | основная камера игрока (perspective) |
| `CAMTYPE_UWREFL=1` | камера подводных отражений (reflection pass) |
| `CAMTYPE_SHADOW=2` | ортогональная камера shadow map |
| `CAMTYPE_ENVMAP=3` | камера генерации cubemap |
| `CAMTYPE_VISCUL=4` | камера frustum culling (для видимости) |
| `CAMTYPE_ACTIVE=5` | указатель на текущую активную камеру (`SetActiveCamera`/`GetActiveCamera`) |

## Контроллеры камеры (`CAMERA_MODE_*`)

`CCameraHandler` содержит массив контроллеров:

| Индекс | `CAMERA_MODE_*` | Имя (`GetName`) | Класс | Особенности |
| ---: | --- | --- | --- | --- |
| 0 | `FIRSTPERSON` | `"fps"` | `CFPSController` | вид от первого лица, `FPSScrollSpeed`, `FPSMouseScale`, `FPSFOV`, `FPSClampPos`; state: `oldHeight`, `rx/ry/rz` |
| 1 | `OVERHEAD` | `"ta"` | `COverheadController` | классическая overhead-камера; `OverheadScrollSpeed`, `OverheadFOV`, `OverheadMinZoomDistance`, `OverheadMaxHeightFactor`, `OverheadTiltSpeed`; state: `height`, `angle`, `flipped` |
| 2 | `SPRING` | `"spring"` | `CSpringController` | камера по умолчанию (`CamMode` default = `CAMERA_MODE_SPRING`); zoom-to-cursor, вращение; state: `rx`, `ry`, `rz`, `dist` |
| 3 | `ROTOVERHEAD` | `"rot"` | `CRotOverheadController` | вращающаяся overhead; state как у FPS: `oldHeight`, `rx/ry/rz` |
| 4 | `FREE` | `"free"` | `CFreeController` | свободный полёт; `CamFree*`; state: `rx/ry/rz`, `vx/vy/vz`, `avx/avy/avz` и мн. др. |
| 5 | `OVERVIEW` | `"ov"` | `COverviewController` | обзор всей карты сверху; `CamOverviewDynamicRotation`; state только `fov` (+ общие позиция/направление) |
| 6 | `DOLLY` | `"dolly"` | `CDollyController` | сценарная камера (NURBS/позиция), управление через `Spring.*DollyCamera*`; `CamDollyFOV` |
| 7 | `DUMMY` | `"dummy"` | `CDummyController` | заглушка, используется при `CAMERA_MODE_LAST`/неактивна |

- `CamModeName` (string, default `""`) имеет приоритет над `CamMode` (int, default 2 = Spring) при выборе стартовой камеры; `CamMode` ограничен 0..6.
- `CamModeName` ищется в `nameModeMap`; `Spring.GetCameraNames()` возвращает таблицу `{name -> index}` для всех 8 контроллеров.
- Оси: движок использует Y-up; XZ — горизонтальная плоскость карты (X/Z — мировые координаты, Y — вверх), см. `Spring.SetCameraTarget` doc.

### Конфигурация контроллеров

| Группа | Ключи (default) |
| --- | --- |
| Общие | `CamModeName` (`""`), `CamMode` (`2`), `WindowedEdgeMove` (`true`), `FullscreenEdgeMove` (`true`), `CamTimeFactor` (`1.0`), `CamTimeExponent` (`4.0`), `CamTransitionMode` (`0` — EXP_DECAY), `CamSpringHalflife` (`100` ms) |
| Spring | `CamSpringEnabled` (`true`, headless false), `CamSpringScrollSpeed` (`10`), `CamSpringFOV` (`45`), `CamSpringMinZoomDistance` (`20`), `CamSpringLockCardinalDirections` (`true`), `CamSpringZoomInToMousePos` (`true`), `CamSpringZoomOutFromMousePos` (`false`), `CamSpringEdgeRotate` (`false`), `CamSpringFastScaleMouseMove` (`0.3`), `CamSpringFastScaleMousewheelMove` (`0.2`), `CamSpringTrackMapHeightMode` (`1` — Terrain; 0 Static, 1 Terrain, 2 Smoothmesh), `CamSpringSmoothMeshBlendMinDist` (`150`), `CamSpringSmoothMeshBlendMaxDist` (`600`) |
| Overhead (`ta`) | `OverheadScrollSpeed` (`10`), `OverheadTiltSpeed` (`1.0`), `OverheadEnabled` (`true`), `OverheadFOV` (`45`), `OverheadMinZoomDistance` (`60`), `OverheadMaxHeightFactor` (`1.0`), `CamOverheadFastScale` (`0.3`), `MiddleClickScrollSpeed` (`0.01`) |
| RotOverhead | `RotOverheadMouseScale` (`0.01`), `RotOverheadScrollSpeed` (`10`), `RotOverheadEnabled` (`true`), `RotOverheadFOV` (`45`), `RotOverheadClampMap` (`true`) |
| FPS | `FPSScrollSpeed` (`10`), `FPSMouseScale` (`0.01`), `FPSEnabled` (`true`), `FPSFOV` (`45`), `FPSClampPos` (`true`) |
| Free | `CamFreeEnabled` (`false`), `CamFreeInvertAlt`, `CamFreeGoForward`, `CamFreeFOV` (`45`), `CamFreeScrollSpeed` (`500`), `CamFreeGravity` (`-500`), `CamFreeSlide`, `CamFreeGroundOffset` (`16`), `CamFreeVelTime`, `CamFreeAngVelTime`, `CamFreeTiltSpeed`, `CamFreeAutoTilt` |
| Overview | `CamOverviewDynamicRotation` (`false`) |
| Dolly | `CamDollyFOV` (`45`) |
| Icons/дистанция | `UseDistToGroundForIcons` (`0.95`) |

- `CamTransitionMode`: 0 = экспоненциальное затухание, 1 = Spring Dampened, 2 = Spring Dampened timed, 3 = Lerp Smoothed; `CamSpringHalflife` — время (ms) до половины пути для Spring Dampened.
- Новая в 2026-09 тема: `CamSpringSmoothMeshBlendMinDist`/`MaxDist` для smoothmesh-tracking (режим 2): ниже minDist следуем рельефу terrain, выше maxDist — smoothmesh, между — интерполяция; tracking применяется и к zoom/drag по миникарте/Lua-движению (changelog 2026-09).

## Lua API камеры

### Чтение

- `Spring.GetCameraState(useTable?)`:
  - `useTable=true` (по умолчанию): таблица с `name` и параметрами `StateMap` (общие `fov`, `px,py,pz`, `dx,dy,dz` + специфичные контроллера);
  - `useTable=false`: `name` + значения кортежем: fps/rot → `oldHeight`; ta → `height, angle, flipped`; spring → `rx, ry, rz, dist`; free → `rx,ry,rz, vx,vy,vz, avx,avy,avz`; overview → без доп. значений.
- `Spring.GetCameraPosition()` → `x,y,z`; `GetCameraDirection()` → `dx,dy,dz`; `GetCameraRotation()` → `rx,ry,rz` (радианы); `GetCameraFOV()` → `vFOV, hFOV`; `GetCameraVectors()` → таблица `{forward, up, right, topFrustumPlane, botFrustumPlane, lftFrustumPlane, rgtFrustumPlane}` (каждый — массив `{x,y,z}`).
- `Spring.WorldToScreenCoords(x,y,z)` → viewport XYZ; `Spring.TraceScreenRay(...)`; `Spring.GetPixelDir(...)`.
- `Spring.GetCameraNames()` → `{ ["spring"]=2, ["ta"]=1, ... }`.

### Управление

- `Spring.SetCameraState(cameraStateTable?, transitionTime?, transitionTimeFactor?, transitionTimeExponent?)`: поля таблицы — числовые/булевы значения параметров контроллера; для переключения контроллера передайте числовое поле `mode` (индекс из `Spring.GetCameraNames()`), строковое поле `name` парсер `ParseCamStateMap` игнорирует; `transitionTime` — длительность перехода (default 0), передаётся прямо в `CCameraHandler::CameraTransition`, где `CameraTransitionExpDecay` считает `timeEnd = timeStart + value * 1000` мс, т.е. **фактически это секунды** (несмотря на устаревший комментарий/doc-аннотацию «in nanoseconds»; проверяйте `CamTransitionMode`: для spring-режимов длительность может игнорироваться). Возвращает `true` при применении; в synced-handle всегда возвращает `false` (но применяет состояние). Factor/Exponent сохраняются для последующих переходов.
- `Spring.SetCameraTarget(x, y, z, transTime?, dirX?, dirY?, dirZ?)`: устанавливает цель камеры (позицию фокуса) с плавным переходом (transTime в секундах, default 0.5; отрицательное → 0); опционально направление; возвращает nil.
- `Spring.SetCameraOffset(posX?, posY?, posZ?, tiltX?, tiltY?, tiltZ?)` — смещение позиции/наклона камеры (default 0).
- Dolly-камера (режим `dolly`): `Spring.RunDollyCamera(runtimeMs)`, `PauseDollyCamera(fraction?)`, `ResumeDollyCamera()`, `SetDollyCameraMode(1|2)` (1 static position, 2 NURBS curve), `SetDollyCameraRelativeMode(1|2)` (1 world, 2 look target relative), `SetDollyCameraPosition(x,y,z)`, `SetDollyCameraLookPosition(x,y,z)`, `SetDollyCameraLookUnit(unitID)`, `SetDollyCameraCurve(degree, cpoints, knots)`, `SetDollyCameraLookCurve(...)`.
- Command/клавиши: `/cam` команды и `CameraHandler::PushAction`; `Spring.GetCameraNames`; callins `CameraRotationChanged(rotX,rotY,rotZ)`, `CameraPositionChanged(posX,posY,posZ)` (unsynced).

## Ограничения и замечания

- `SetCameraState` не валидирует «лишние» поля строго: неизвестные числовые/булевы ключи сохраняются в `StateMap` (до 32 пар), но контроллер их игнорирует; для смены контроллера используйте числовое `mode` (индекс из `Spring.GetCameraNames()`), строковое `name` игнорируется.
- `SetCameraState` в synced Lua возвращает `false` всегда (но применяет состояние); вызывайте из unsynced LuaUI/LuaRules.
- `SetCameraState(nil, ...)` использует текущее состояние (`camHandler->GetState()`) — удобно для смены только transition-параметров.
- `SetCameraOffset` — дополнительное смещение поверх контроллера; оно не сбрасывается автоматически при смене режима, задавайте нули при необходимости.
- Позиция/направление камеры в `GetCameraState` (общие `px/py/pz/dx/dy/dz/fov`) — это вычисленные значения камеры; для spring-режима фактическая позиция также зависит от `dist`/`rx/ry/rz`.
- Иконки юнитов vs 3D-модель зависят от `UseDistToGroundForIcons`, `UnitIconDist` и режима камеры (`GetUseDistToGroundForIcons`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Камера не переключилась | Передали строку `name` вместо числового `mode` | `state.mode = Spring.GetCameraNames().spring` |
| Переход мгновенный/слишком долгий | `transitionTime` трактуется как секунды; для spring-режимов может игнорироваться | Указать нужное значение в секундах; проверить `CamTransitionMode` |
| `SetCameraState` вернул false | Вызов из synced-контекста | Вызывать в LuaUI/unsynced; состояние применяется даже при false |
| Камера смещена после смены режима | Остался ненулевой `SetCameraOffset` | Сбросить offset нулями |
| Камера смотрит не туда после `SetCameraState` | В state переданы только `rx/ry/rz` без учёта `dist`/позиции | Использовать полный state из `GetCameraState()` |
| Dolly-камера не запускается | Не заданы curve/position/mode | Задать `SetDollyCameraMode`/`Position`/`Curve`, затем `RunDollyCamera` |

## Связанные разделы

- [Архитектура рендеринга](index.md)
- [OpenGL API](opengl-api.md)
- [Culling и LOD](culling-lod-instancing.md)
- [Lua API: Spring](../lua-api/namespaces/spring.md)
- [Проект 07: анимированный объект](../projects/07-animated-unit.md)

## Следующий шаг

Разберитесь, как камера влияет на видимость и LOD: [Culling, LOD, batching и instancing](culling-lod-instancing.md).

??? info "Источники и проверка достоверности"
    - [Camera.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera.h), [Camera.cpp:46, 219-235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera.cpp#L219-L235), [CameraHandler.h:20-35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CameraHandler.h#L20-L35), [CameraHandler.cpp:46-60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CameraHandler.cpp#L46-L60), [CameraHandler.cpp:347-366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CameraHandler.cpp#L347-L366).
    - [SpringController.cpp:31-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/SpringController.cpp#L31-L43), [OverheadController.cpp:20-27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/OverheadController.cpp#L20-L27), [RotOverheadController.cpp:18-22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/RotOverheadController.cpp#L18-L22), [FPSController.cpp:16-20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/FPSController.cpp#L16-L20), [FreeController.cpp:21-32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Camera/FreeController.cpp#L21-L32), [MiniMap.cpp:60-83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MiniMap.cpp#L60-L83).
    - [LuaUnsyncedRead.cpp:3151-3245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3151-L3245), [LuaUnsyncedCtrl.cpp:1228-1530](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1228-L1530).
    - Статус `VERIFIED_SOURCE`; примеры `DOCUMENTED`.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L1228-L1268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1228-L1268)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L1269-L1299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1269-L1299)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L1300-L1345](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1300-L1345)
      - [rts/Lua/LuaUnsyncedCtrl.cpp#L1350-L1530](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1350-L1530)
      - [rts/Lua/LuaUnsyncedRead.cpp#L3151-L3167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3151-L3167)
      - [rts/Lua/LuaUnsyncedRead.cpp#L3170-L3245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3170-L3245)
