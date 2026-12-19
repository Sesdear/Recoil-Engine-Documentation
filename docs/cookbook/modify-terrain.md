# Изменить рельеф / тип участка карты

**Статус:** `VERIFIED_SOURCE` для `Spring.SetHeightMapFunc`, `SetHeightMap`, `LevelHeightMap`, `AdjustHeightMap`, `RevertHeightMap`, `SetMapSquareTerrainType`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Поднять/опустить/выровнять участок карты, восстановить исходную высоту или изменить тип поверхности (terrain type) из synced-кода.

## Контекст

- Все перечисленные функции — **synced-only** (`LuaSyncedCtrl.cpp`): доступны в `LuaRules`/`LuaGaia` synced, но не в LuaUI и не в unsynced `draw.lua`.
- Координаты `x`, `z` — в **мировых координатах (elmos)**, как `Game.mapSizeX/Z`; высота — в elmos. Внутри движок квантует их по `Game.squareSize` (`SQUARE_SIZE`, 8 elmos) ([`LuaSyncedCtrl.cpp#L6349`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6349)).
- Если деформация карты отключена (`Game.mapDamage == false` или `DisableMapDamage=1` в ModOptions), `LevelHeightMap`/`AdjustHeightMap`/`RevertHeightMap`/`SetHeightMapFunc`/`SetHeightMap` возвращаются без изменений ([`LuaSyncedCtrl.cpp#L6377`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6377), [`GameSetup.cpp#L638`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L638)).

## Минимальный пример: кратер по команде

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

## Пояснение

### `Spring.SetHeightMapFunc(func, ...)`

Выполняет `func` в специальном контексте, где разрешён `Spring.SetHeightMap`; после выполнения пересчитывает затронутую область карты и возвращает суммарное изменение высоты (`absTotalHeightMapAmountChanged`) ([`LuaSyncedCtrl.cpp#L6597`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6597)). Вложенный вызов `SetHeightMapFunc` запрещён (`recursion is not permitted`). Аргументы после функции передаются в неё; внутри можно использовать замыкания.

### `Spring.SetHeightMap(x, z, height, terraform?)`

- Можно вызывать **только внутри `SetHeightMapFunc`**; вне неё — Lua-ошибка `SetHeightMap() can only be called in SetHeightMapFunc()` ([`LuaSyncedCtrl.cpp#L6551`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6551)).
- `terraform` — коэффициент `0..1`: при `1` высота устанавливается точно, при `0.5` — на половину разницы от старой; если аргумент не передан, высота ставится точно.
- Возвращает `heightDiff` (разницу высот) или `nil`/`0` вне карты.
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
-- x, z в elmos; тип должен быть допустимым индексом terrain types (0..CMapInfo::NUM_TERRAIN_TYPES-1)
local oldType = Spring.SetMapSquareTerrainType(x, z, newType)
```

`Spring.SetMapSquareTerrainType(x, z, newType)` возвращает старый тип или `nil`/ошибку при выходе координат за карту ([`LuaSyncedCtrl.cpp#L7190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7190)). Внутри координаты переводятся в клетки карты (`hx = x / SQUARE_SIZE`, затем `>> 1`) — типовая карта имеет вдвое меньшее разрешение, чем heightmap. Меняйте тип только в synced-коде; значение `newType` должно существовать в `mapInfo->terrainTypes` (список можно прочитать через `Spring.GetTerrainTypeData(i)`).

### Визуальная текстура клетки

`Spring.SetMapSquareTexture(texSqrX, texSqrY, luaTexName)` — **unsynced** (`LuaUnsyncedCtrl`), меняет только локальную визуальную текстуру (не синхронизируется) и не является изменением terrain type ([`LuaUnsyncedCtrl.cpp#L2044`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2044)).

## Ограничения

- Деформация рельефа — синхронизируемое изменение: вызывайте её детерминированно и в одинаковом порядке у всех клиентов. Не используйте `os.time`/`math.random` из локального состояния для расчёта высот.
- Дорогие операции на большой площади (сотни тысяч клеток) вызывают пик нагрузки и пересчёт pathfinding; делайте терраформирование порциями по кадрам или ограничивайте область.
- При `DisableMapDamage=1`/`Game.mapDamage == false` изменения не применяются.
- `SetHeightMapFunc` выполняет переданную функцию синхронно; ошибка внутри неё прерывает вызов и логируется движком.
- Не используйте `Spring.SetHeightMap` в LuaUI и не пытайтесь обойти это через `VFS`/`loadstring`: функция зарегистрирована только в synced-контексте.

## Связанные разделы

- [../maps/terrain-deformation.md](../maps/terrain-deformation.md) · [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md) · [../maps/custom-terrain.md](../maps/custom-terrain.md)
- [map-data.md](map-data.md) · [../configuration/modrules.md](../configuration/modrules.md)
