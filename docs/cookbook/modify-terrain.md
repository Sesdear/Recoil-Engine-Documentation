# Изменить рельеф / тип участка карты

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.SetHeightMapFunc`, `SetHeightMap`, `LevelHeightMap`, `AdjustHeightMap`, `RevertHeightMap`, `SetMapSquareTerrainType`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Поднять/опустить/выровнять участок карты, восстановить исходную высоту или изменить тип поверхности (terrain type) из synced-кода.

## Контекст

- Все перечисленные функции — **synced-only** (`LuaSyncedCtrl.cpp`): доступны в `LuaRules`/`LuaGaia` synced, но не в LuaUI и не в unsynced `draw.lua`.
- Координаты `x`, `z` — в **мировых координатах (elmos)**, как `Game.mapSizeX/Z`; высота — в elmos. Внутри движок квантует их по `Game.squareSize` (`SQUARE_SIZE`, 8 elmos) ([`LuaSyncedCtrl.cpp#L6349`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6349)).
- Если деформация карты отключена (`Game.mapDamage == false` или `DisableMapDamage=1` в ModOptions), `LevelHeightMap`/`AdjustHeightMap`/`RevertHeightMap`/`SetHeightMapFunc`/`SetHeightMap` возвращаются без изменений ([`LuaSyncedCtrl.cpp#L6377`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6377), [`GameSetup.cpp#L638`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L638)).

## Минимальный пример

```lua
-- LuaRules/Gadgets/terraform_example.lua
function gadget:GetInfo()
    return {
        name    = "Terraform Example",
        desc    = "Делает воронку/насыпь в точке по команде /luarules crater x z radius depth",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local function MakeCrater(cx, cz, radius, depth)
    if not Game.mapDamage then
        Spring.Echo("[terraform] map damage disabled")
        return
    end

    local changed = Spring.SetHeightMapFunc(function()
        local step = Game.squareSize
        local minX = math.max(0, cx - radius)
        local maxX = math.min(Game.mapSizeX, cx + radius)
        local minZ = math.max(0, cz - radius)
        local maxZ = math.min(Game.mapSizeZ, cz + radius)

        for z = minZ, maxZ, step do
            for x = minX, maxX, step do
                local dx, dz = x - cx, z - cz
                local dist = math.sqrt(dx * dx + dz * dz)
                if dist < radius then
                    local falloff = 1.0 - (dist / radius)
                    local oldH = Spring.GetGroundHeight(x, z)
                    local newH = math.max(-500, oldH - depth * falloff * falloff)
                    -- terraform = 1: применить полностью за вызов
                    Spring.SetHeightMap(x, z, newH, 1.0)
                end
            end
        end
    end)

    Spring.Echo("[terraform] changed height amount:", changed)
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("crater", function(cmd, line, words, playerID)
        local x, z, radius, depth = tonumber(words[1]), tonumber(words[2]), tonumber(words[3]), tonumber(words[4])
        if not (x and z and radius and depth) then
            Spring.Echo("[terraform] usage: /luarules crater <x> <z> <radius> <depth>")
            return true
        end
        MakeCrater(x, z, radius, depth)
        return true
    end, " <x> <z> <radius> <depth>: выкопать воронку")
end
```

`MakeCrater` проверяет `Game.mapDamage`, затем выполняет функцию в `Spring.SetHeightMapFunc`, обходя квадрат вокруг `cx, cz` с шагом `Game.squareSize` и уменьшая высоту точек внутри радиуса по квадратичному профилю (`falloff^2`). `Spring.SetHeightMap(x, z, newH, 1.0)` внутри проверяет границы карты и применяет новую высоту; после завершения функция возвращает суммарное изменение высоты, которое печатается в лог.

## Проверка результата

1. Запустите матч с включённой деформацией карты (`Game.mapDamage == true`, `DisableMapDamage` не задан) и картой, на которой есть место для теста.
2. Выполните `/luarules crater <x> <z> <radius> <depth>`, например `/luarules crater 2000 2000 200 50` (координаты в элмо; проверьте, что точка внутри карты).
3. Ожидаемо в `infolog.txt`: `[terraform] changed height amount: <число>`, рельеф в указанной области понизился с плавным кратером; при `Game.mapDamage == false` — `[terraform] map damage disabled` и рельеф не меняется.
4. Сравните высоту до и после через `Spring.GetGroundHeight(x, z)`; при ошибке аргументов — сообщение об использовании команды.

## Пояснение

### `Spring.SetHeightMapFunc(func, ...)`

Выполняет `func` в специальном контексте, где разрешён `Spring.SetHeightMap`; после выполнения пересчитывает затронутую область карты и возвращает суммарное изменение высоты (`absTotalHeightMapAmountChanged`) ([`LuaSyncedCtrl.cpp#L6597`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6597)). Вложенный вызов `SetHeightMapFunc` запрещён (`recursion is not permitted`). Аргументы после функции передаются в неё; внутри можно использовать замыкания.

### `Spring.SetHeightMap(x, z, height, terraform?)`

- Можно вызывать **только внутри `SetHeightMapFunc`**; вне неё — Lua-ошибка `SetHeightMap() can only be called in SetHeightMapFunc()` ([`LuaSyncedCtrl.cpp#L6551`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6551)).
- `terraform` — коэффициент масштабирования (по умолчанию `1`): при `1` высота устанавливается точно, при `0.5` — на половину разницы от старой; если аргумент не передан, высота ставится точно. Значение вне карты игнорируется (возврат `0`).
- Возвращает `heightDiff` (разницу высот) или `0` вне карты.
- `x`, `z` квантуются делением на `SQUARE_SIZE`; для равномерного обхода используйте шаг `Game.squareSize`.

### Прямые функции без `SetHeightMapFunc`

Доступны две перегрузки для точки и прямоугольника ([`LuaSyncedCtrl.cpp#L6356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6356), [`LuaSyncedCtrl.cpp#L6400`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6400), [`LuaSyncedCtrl.cpp#L6436`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6436)):

```text
Spring.LevelHeightMap(x, z, height)                 -- выровнять точку
Spring.LevelHeightMap(x1, z1, x2, z2, height?)      -- выровнять прямоугольник
Spring.AdjustHeightMap(x, z, delta)                 -- добавить высоту точке
Spring.AdjustHeightMap(x1, z1, x2, z2, delta?)      -- добавить высоту прямоугольнику
Spring.RevertHeightMap(x, z, originalFactor)        -- вернуть к исходной высоте (factor 0..1)
Spring.RevertHeightMap(x1, z1, x2, z2, factor?)
```

`LevelHeightMap`/`AdjustHeightMap`/`RevertHeightMap` сразу меняют `readMap` и вызывают `mapDamage->RecalcArea`; они проще для прямоугольных площадок, но менее гибкие, чем `SetHeightMapFunc` (нельзя произвольно менять высоту по формуле без обхода).

### Изменение типа поверхности

```lua
-- x, z в elmos; тип должен быть допустимым индексом terrain types (0..NUM_TERRAIN_TYPES-1)
local oldType = Spring.SetMapSquareTerrainType(x, z, newType)
```

`Spring.SetMapSquareTerrainType(x, z, newType)` возвращает старый тип; при выходе координат за карту выбрасывается Lua-ошибка (`Out of range`). Значение `newType` в реализации приводится к int и ограничивается диапазоном `0..NUM_TERRAIN_TYPES-1` (`std::clamp`), но используйте допустимый индекс типа из `mapInfo->terrainTypes` ([`LuaSyncedCtrl.cpp#L7190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7190)). Внутри координаты переводятся в клетки карты (`hx = x / SQUARE_SIZE`, затем `>> 1`) — типовая карта имеет вдвое меньшее разрешение, чем heightmap. Список типов можно прочитать через `Spring.GetTerrainTypeData(i)`. Меняйте тип только в synced-коде.

### Визуальная текстура клетки

`Spring.SetMapSquareTexture(texSqrX, texSqrY, luaTexName)` — **unsynced** (`LuaUnsyncedCtrl`), меняет только локальную визуальную текстуру (не синхронизируется) и не является изменением terrain type ([`LuaUnsyncedCtrl.cpp#L2044`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2044)). В synced-контексте функция возвращает без действия.

??? note "Внутреннее устройство движка (C++): heightmap, terrain type и map damage"
    - `ParseMapParams`/`ParseParams` (`LuaSyncedCtrl.cpp` L6300–L6350) квантуют координаты по `SQUARE_SIZE`, ограничивают индексы `[0, mapDims.mapx/mapy]` и поддерживают формы `(x,z,value)` и `(x1,z1,x2,z2,value)`.
    - `LevelHeightMap`/`AdjustHeightMap`/`RevertHeightMap` (`L6356–L6500`) при `mapDamage->Disabled()` возвращают 0 без изменений; иначе меняют `readMap->SetHeight`/`AddHeight`/`SetHeight` и вызывают `mapDamage->RecalcArea(x1,x2,z1,z2)`. `RevertHeightMap` при `origFactor == 1.0` восстанавливает `origMap`, иначе смешивает `origFactor * origMap + (1 - origFactor) * currMap`.
    - `SetHeightMapFunc` (`L6597–L6635`) проверяет `inHeightMap` (рекурсия запрещена), выставляет его на время выполнения, вызывает Lua-функцию с переданными аргументами, затем сбрасывает флаг и вызывает `RecalcArea`; возвращает `heightMapAmountChanged` (сумму модулей изменений).
    - `SetHeightMap` (`L6545–L6595`) требует `inHeightMap`; для координат вне `[0, mapDims.mapx]`/`[0, mapDims.mapy]` возвращает `0`; `height = oldHeight` при отсутствии 4-го аргумента, иначе `oldHeight + (h - oldHeight) * t`; возвращает `heightDiff` (float). `x`/`z` — `(int)(xl / SQUARE_SIZE)`.
    - `SetMapSquareTerrainType` (`L7190–L7217`) переводит `x,z` в `hx=(int)(x/SQUARE_SIZE)`, проверяет границы и выбрасывает `luaL_error("Out of range...")`, затем `tx = hx >> 1`, `tz = hz >> 1`, читает/пишет `readMap->GetTypeMapSynced()[tz * mapDims.hmapx + tx]` с `std::clamp(ntt, 0, NUM_TERRAIN_TYPES - 1)`, вызывает `pathManager->TerrainChange(...)` и возвращает старый тип.
    - `SetMapSquareTexture` (`LuaUnsyncedCtrl.cpp` L2044–L2075) при `GetHandleSynced(L)` возвращает 0; иначе меняет локальную текстуру клетки.
    - `Game.mapDamage` заполняется из `MapInfo`/`modInfo`; `DisableMapDamage` читается в `GameSetup.cpp` L638 как ModOption `GAME\ModOptions\DisableMapDamage` (default `"0"`).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `SetHeightMap() can only be called in SetHeightMapFunc()` | Вызов `Spring.SetHeightMap` вне `Spring.SetHeightMapFunc` | Оберните цикл изменения высоты в `Spring.SetHeightMapFunc(function() ... end)` |
| `SetHeightMapFunc() recursion is not permitted` | Вложенный вызов `SetHeightMapFunc` | Не вызывайте его из функции внутри другого `SetHeightMapFunc` |
| `[terraform] map damage disabled` / рельеф не меняется | `Game.mapDamage == false` или `DisableMapDamage=1` | Включите деформацию карты в ModOptions/карте; проверьте `Game.mapDamage` |
| Изменения затрагивают не те клетки / ступени | Координаты не кратны `Game.squareSize` или используется шаг 1 вместо 8 | Обходите с шагом `Game.squareSize`; помните, что движок квантует координаты по 8 элмо |
| `Out of range` при изменении terrain type | `x`/`z` вне карты | Проверяйте `Spring.IsPosInMap(x, z)` перед вызовом |
| Terrain type не меняется на ожидаемый | `newType` вне допустимого диапазона или неверный индекс из `mapInfo->terrainTypes` | Прочитайте типы через `Spring.GetTerrainTypeData(i)`; значение клэмпится к `0..NUM_TERRAIN_TYPES-1` |
| Лаг/просадка симуляции при терраформировании | Обработка огромной площади за один вызов и пересчёт pathfinding | Ограничьте область/радиус или разбейте изменение на порции по кадрам |
| Текстура клетки изменилась только у вас | `SetMapSquareTexture` — unsynced/локальная функция | Для синхронизируемого изменения типа поверхности используйте `SetMapSquareTerrainType` |

## Ограничения

- Деформация рельефа — синхронизируемое изменение: вызывайте её детерминированно и в одинаковом порядке у всех клиентов. Не используйте `os.time`/`math.random` из локального состояния для расчёта высот.
- Дорогие операции на большой площади (сотни тысяч клеток) вызывают пик нагрузки и пересчёт pathfinding; делайте терраформирование порциями по кадрам или ограничивайте область.
- При `DisableMapDamage=1`/`Game.mapDamage == false` изменения не применяются.
- `SetHeightMapFunc` выполняет переданную функцию синхронно; ошибка внутри неё прерывает вызов и логируется движком.
- Не используйте `Spring.SetHeightMap` в LuaUI и не пытайтесь обойти это через `VFS`/`loadstring`: функция зарегистрирована только в synced-контексте.

## Связанные разделы

- [../maps/terrain-deformation.md](../maps/terrain-deformation.md) · [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md) · [../maps/custom-terrain.md](../maps/custom-terrain.md)
- [map-data.md](map-data.md) · [../configuration/modrules.md](../configuration/modrules.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedCtrl.cpp` L6300–L6635, L7190–L7217; `rts/Lua/LuaUnsyncedCtrl.cpp` L2044–L2075; `rts/Game/GameSetup.cpp` L638; `rts/Lua/LuaConstGame.cpp` L84.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
