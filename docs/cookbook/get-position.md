# Получить позицию и ориентацию юнита

**Статус:** `VERIFIED_SOURCE` для `Spring.GetUnitPosition`, `GetUnitDirection`, `GetUnitRotation`, `GetUnitVelocity`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Узнать координаты юнита (базовую точку, середину, точку прицеливания), направление/поворот или скорость — для логики, прицеливания, HUD или отладки.

## Контекст

- Доступно в synced и unsynced Lua (`LuaSyncedRead`), но в `LuaUI` действуют ограничения LOS: для невидимого/чужого юнита возможны `nil` или искажённые координаты (error vector), а `GetUnitPosition` может вернуть данные только для видимых юнитов ([`LuaSyncedRead.cpp#L530`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L530)).
- В synced `LuaRules` (`FullRead=true`) координаты доступны для всех юнитов.

## Минимальный пример

```lua
-- Фрагмент для synced-гаджета или LuaUI-виджета
local function DescribeUnit(unitID)
    local x, y, z = Spring.GetUnitPosition(unitID)
    if not x then
        return "unit not visible or invalid"
    end

    -- midPos = true, aimPos = true => 9 возвратов
    local bx, by, bz, mx, my, mz, ax, ay, az = Spring.GetUnitPosition(unitID, true, true)
    local fx, fy, fz, rx, ry, rz, ux, uy, uz = Spring.GetUnitDirection(unitID)
    local pitch, yaw, roll = Spring.GetUnitRotation(unitID)
    local vx, vy, vz = Spring.GetUnitVelocity(unitID)

    return string.format(
        "base=(%.1f,%.1f,%.1f) mid=(%.1f,%.1f,%.1f) aim=(%.1f,%.1f,%.1f) " ..
        "front=(%.2f,%.2f,%.2f) rot=(%.2f,%.2f,%.2f) vel=(%.1f,%.1f,%.1f)",
        x, y, z, mx or x, my or y, mz or z, ax or x, ay or y, az or z,
        fx or 0, fy or 0, fz or 0, pitch or 0, yaw or 0, roll or 0,
        vx or 0, vy or 0, vz or 0
    )
end
```

## Пояснение

### `Spring.GetUnitPosition(unitID, midPos?, aimPos?)`

Возвращает до 9 чисел ([`LuaSyncedRead.cpp#L4472`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4472), [`LuaSyncedRead.cpp#L530`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L530)):

| Аргументы | Возвраты |
|---|---|
| `GetUnitPosition(id)` | `x, y, z` — базовая позиция (`pos`) |
| `GetUnitPosition(id, true)` | `baseX, baseY, baseZ, midX, midY, midZ` |
| `GetUnitPosition(id, true, true)` | `baseX..3, midX..3, aimX..3` |
| `GetUnitPosition(id, false, true)` | `baseX..3, aimX..3` (mid пропускается) |

`midPos` и `aimPos` — необязательные флаги; при `false`/`nil` соответствующие тройки не добавляются в стек результатов. Если юнит не существует или не виден, функция может не вернуть значений.

### Другие функции

- `Spring.GetUnitBasePosition(unitID)` — только `x, y, z` без вычисления mid/aim ([`LuaSyncedRead.cpp#L4493`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4493)).
- `Spring.GetUnitDirection(unitID)` — `frontX..frontZ, rightX..rightZ, upX..upZ` (9 чисел) ([`LuaSyncedRead.cpp#L4552`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4552)).
- `Spring.GetUnitRotation(unitID)` — `pitch, yaw, roll` в радианах ([`LuaSyncedRead.cpp#L4537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4537)).
- `Spring.GetUnitVelocity(unitID)` — `vx, vy, vz` (elmos/кадр); в реализации источник — `GetWorldObjectVelocity` ([`LuaSyncedRead.cpp#L4612`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4612)).
- `Spring.GetUnitHeading(unitID)` — целочисленный heading в единицах движка (если нужен угол без чтения матрицы).

### Расстояние между юнитами

```lua
local function Distance2D(idA, idB)
    local ax, _, az = Spring.GetUnitPosition(idA)
    local bx, _, bz = Spring.GetUnitPosition(idB)
    if not ax or not bx then
        return nil
    end
    local dx, dz = ax - bx, az - bz
    return math.sqrt(dx * dx + dz * dz)
end
```

Для поиска ближайших юнитов не перебирайте всех вручную каждый кадр — используйте `Spring.GetUnitsInCylinder`/`GetUnitsInRectangle` и кэшируйте результат (см. [optimize-lua-queries.md](optimize-lua-queries.md)).

## Ограничения

- В `LuaUI` координаты чужих юнитов могут быть искажены error vector'ом; не используйте их для точной стрельбы из виджета.
- `GetUnitPosition` возвращает ошибку/искажение для не-союзных юнитов, если у handle нет `FullRead` ([`LuaSyncedRead.cpp#L538`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L538)).
- Не сохраняйте координаты «навсегда»: юнит движется, а после уничтожения его ID может быть переиспользован. Проверяйте `Spring.ValidUnitID(unitID)` или обрабатывайте `UnitDestroyed`.

## Связанные разделы

- [../units/movement-basics.md](../units/movement-basics.md) · [../units/commands.md](../units/commands.md) · [../movement/index.md](../movement/index.md)
- [modify-speed.md](modify-speed.md) · [optimize-lua-queries.md](optimize-lua-queries.md)
