# Получить позицию и ориентацию юнита

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.GetUnitPosition`, `GetUnitDirection`, `GetUnitRotation`, `GetUnitVelocity`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Узнать координаты юнита (базовую точку, середину, точку прицеливания), направление/поворот или скорость — для логики, прицеливания, HUD или отладки.

## Контекст

- Доступно в synced и unsynced Lua (`LuaSyncedRead`), но в `LuaUI` действуют ограничения LOS: для невидимого/чужого юнита возможны `nil` или искажённые координаты (error vector), а `GetUnitPosition` может вернуть данные только для видимых юнитов ([`LuaSyncedRead.cpp#L530`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L530)).
- В synced `LuaRules` (`FullRead=true`) координаты доступны для всех юнитов.
- `GetUnitVelocity` возвращает `vx, vy, vz, speed` (элмо/кадр; 4-е значение — модуль скорости). `GetUnitRotation` возвращает `pitch, yaw, roll` в радианах. `GetUnitHeading` возвращает heading в единицах движка; второй аргумент `true` переводит его в радианы.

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
    local vx, vy, vz, speed = Spring.GetUnitVelocity(unitID)

    return string.format(
        "base=(%.1f,%.1f,%.1f) mid=(%.1f,%.1f,%.1f) aim=(%.1f,%.1f,%.1f) " ..
        "front=(%.2f,%.2f,%.2f) rot=(%.2f,%.2f,%.2f) vel=(%.1f,%.1f,%.1f) speed=%.1f",
        x, y, z, mx or x, my or y, mz or z, ax or x, ay or y, az or z,
        fx or 0, fy or 0, fz or 0, pitch or 0, yaw or 0, roll or 0,
        vx or 0, vy or 0, vz or 0, speed or 0
    )
end
```

Функция сначала запрашивает базовую позицию; если юнит невидим или ID неверный, возвращается строка `unit not visible or invalid`. Затем она запрашивает дополнительные позиции (`midPos`, `aimPos`), векторы направления, углы поворота и скорость.

## Проверка результата

1. Поместите пример в synced-гаджет или LuaUI-виджет. Для быстрой проверки в LuaUI-виджете можно временно вызывать функцию для выделенного юнита:
   ```lua
   -- Временная проверка в LuaUI-виджете (например, в KeyPress)
   local selected = Spring.GetSelectedUnits()
   if selected[1] then
       Spring.Echo("[pos] " .. DescribeUnit(selected[1]))
   end
   ```
2. Запустите матч, выделите видимого юнита и вызовите проверку. Ожидаемо в `infolog.txt` появится строка `[pos] base=(...) mid=(...) aim=(...) front=(...) rot=(...) vel=(...) speed=...` с числовыми значениями.
3. Для невидимого/чужого юнита в LuaUI ожидается `unit not visible or invalid` либо искажённые координаты error vector.
4. В synced-гаджете координаты должны быть доступны для любого существующего юнита.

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
- `Spring.GetUnitVelocity(unitID)` — `vx, vy, vz, speed` (элмо/кадр; 4-е значение `speed` — длина вектора скорости); в реализации источник — `GetWorldObjectVelocity` ([`LuaSyncedRead.cpp#L4612`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4612)).
- `Spring.GetUnitHeading(unitID, convertToRadians?)` — heading в единицах движка; при `convertToRadians = true` возвращается угол в радианах ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp)).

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

Квадратный корень из суммы квадратов разниц по X/Z даёт расстояние по горизонтали; если один из юнитов не видим, функция возвращает `nil`. Для поиска ближайших юнитов не перебирайте всех вручную каждый кадр — используйте `Spring.GetUnitsInCylinder`/`GetUnitsInRectangle` и кэшируйте результат (см. [optimize-lua-queries.md](optimize-lua-queries.md)).

??? note "Внутреннее устройство движка (C++): позиция, направление и error vector"
    - `GetUnitPosition` (`LuaSyncedRead.cpp` L4488–L4491) вызывает `GetSolidObjectPosition(L, ParseUnit(...), false)`. `ParseUnit` (`LuaSyncedRead.cpp` L618–L630) проверяет `LuaUtils::IsUnitVisible` — поэтому в LuaUI невидимый юнит даёт `nil`; в synced `FullRead` это пропускается.
    - `GetSolidObjectPosition` (`LuaSyncedRead.cpp` L530–L564): для не-союзного юнита добавляет `GetLuaErrorVector(readAllyTeam, fullRead)` к `pos`, `midPos`, `aimPos`; при `fullRead` ошибка равна `ZeroVector`. Число возвратов — `3 + 3*returnMidPos + 3*returnAimPos`.
    - `GetUnitDirection` (`LuaSyncedRead.cpp` L4566–L4600) возвращает 9 значений `frontdir`, `rightdir`, `updir` через `ParseInLosUnit`; `GetUnitRotation` (`L4546–L4550`) использует `GetSolidObjectRotation` (углы Эйлера PYR); `GetUnitHeading` (`L4590–L4610`) при `convertToRadians=true` умножает `heading` на `PI / 32768.0f`.
    - `GetWorldObjectVelocity` (`LuaSyncedRead.cpp` L508–L518) выталкивает 4 значения: `speed.x`, `speed.y`, `speed.z`, `speed.w`; `CWorldObject::speed` — `float4` в элмо/кадр, `.w = |velocity|`.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `DescribeUnit` возвращает `unit not visible or invalid` | Юнит невидим в LuaUI (LoS) или неверный `unitID` | Проверьте `Spring.ValidUnitID`/видимость; выполняйте точные вычисления в synced-гаджете |
| Координаты врага «прыгают»/искажены | LuaUI получает error vector для не-союзного юнита | Не используйте координаты из LuaUI для точной стрельбы/логики; берите их из synced-данных |
| `GetUnitPosition(unitID, true, true)` возвращает меньше 9 значений? | Флаги переданы не как `boolean` или функция вернула `nil` для невидимого юнита | Передавайте `true, true` и проверяйте первое значение на `nil` |
| `GetUnitVelocity` возвращает 4 значения, а не 3 | Четвёртое значение — `speed` (модуль скорости) | Принимайте `vx, vy, vz, speed`; если нужны только компоненты, игнорируйте 4-й |
| `GetUnitRotation`/`GetUnitHeading` в неожиданных единицах | Углы rotation — радианы; heading — единицы движка без `true` | Для heading передайте `true` или используйте `GetUnitDirection` |
| Ошибка в LuaUI при вызове в synced-цикле | `GetUnitPosition`/`GetUnitDirection` — read-функции, но в LuaUI ограничены видимостью, а не synced-контекстом | Для HUD используйте видимые юниты; для игровой логики — synced `LuaRules` |

## Ограничения

- В `LuaUI` координаты чужих юнитов могут быть искажены error vector'ом; не используйте их для точной стрельбы из виджета.
- `GetUnitPosition` возвращает ошибку/искажение для не-союзных юнитов, если у handle нет `FullRead` ([`LuaSyncedRead.cpp#L538`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L538)).
- Не сохраняйте координаты «навсегда»: юнит движется, а после уничтожения его ID может быть переиспользован. Проверяйте `Spring.ValidUnitID(unitID)` или обрабатывайте `UnitDestroyed`.
- `GetUnitDirection`/`GetUnitRotation`/`GetUnitVelocity` используют `ParseInLosUnit`: в LuaUI для невидимого юнита вернут `nil`/не вернут значений.

## Связанные разделы

- [../units/movement-basics.md](../units/movement-basics.md) · [../units/commands.md](../units/commands.md) · [../movement/index.md](../movement/index.md)
- [modify-speed.md](modify-speed.md) · [optimize-lua-queries.md](optimize-lua-queries.md) · [map-data.md](map-data.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedRead.cpp` L508–L564, L618–L630, L4472–L4612.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
