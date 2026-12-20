# Читать данные карты

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Game.*`, `Spring.GetGroundHeight`, `GetGroundNormal`, `GetGroundInfo`, `GetMetalMapSize`, `GetMetalAmount`, `GetTerrainTypeData`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Получить размеры карты, высоту/наклон рельефа, залежи металла и параметры типа поверхности — для размещения юнитов, генерации построек, ИИ или HUD.

## Контекст

- `Game.*` — константы, доступные во всех окружениях (`LuaRules`, `LuaUI`, `LuaMenu`, `LuaIntro`) ([`LuaConstGame.cpp#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L47), [`LuaConstGame.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L95)).
- Функции чтения рельефа/металла/типов поверхности находятся в `LuaSyncedRead` (`Spring.GetGroundHeight`, `GetGroundNormal`, `GetGroundInfo`, `GetMetalMapSize`, `GetMetalAmount`, `GetTerrainTypeData`) и доступны как в synced, так и в unsynced-контекстах. Высота в `LuaUI` читается из локальной (unsynced) карты: `CGround::GetHeightReal(..., synced=false)`.
- Координаты мира измеряются в **elmos**, а высота/тип/металл квантуются по клеткам карты (`Game.squareSize`, `Game.metalMapSquareSize`); не путайте мировые координаты с индексами клеток.

## Минимальный пример

```lua
-- Фрагмент для synced-гаджета или LuaUI-виджета
local function DescribeMap(x, z)
    local sizeX, sizeZ = Game.mapSizeX, Game.mapSizeZ
    local square = Game.squareSize
    local metalSquare = Game.metalMapSquareSize

    local inPlayArea, inMap = Spring.IsPosInMap(x, z)
    if not inMap then
        return string.format("map %dx%d elmos (pos %.0f,%.0f is outside)", sizeX, sizeZ, x, z)
    end

    local height = Spring.GetGroundHeight(x, z)
    local nx, ny, nz, slope = Spring.GetGroundNormal(x, z)

    local ix, iz, terrainTypeIndex, terrainName, metalExtraction,
          hardness, tankSpeed, kbotSpeed, hoverSpeed, shipSpeed, receiveTracks =
        Spring.GetGroundInfo(x, z)

    -- Металл-карта: координаты в клетках metal map
    local mx = math.floor(x / metalSquare)
    local mz = math.floor(z / metalSquare)
    local metalMapX, metalMapZ = Spring.GetMetalMapSize()
    mx = math.max(0, math.min(metalMapX - 1, mx))
    mz = math.max(0, math.min(metalMapZ - 1, mz))
    local metal = Spring.GetMetalAmount(mx, mz)

    return string.format(
        "map=%dx%d sq=%d height=%.1f slope=%.2f terrain=%s(%d) metal=%.0f(клетка %d,%d)",
        sizeX, sizeZ, square, height, slope or 0, terrainName or "?", terrainTypeIndex or -1,
        metal or 0, mx, mz
    ), {
        ix = ix, iz = iz, hardness = hardness, tankSpeed = tankSpeed,
        kbotSpeed = kbotSpeed, hoverSpeed = hoverSpeed, shipSpeed = shipSpeed,
        receiveTracks = receiveTracks, normal = { nx, ny, nz },
    }
end
```

Функция проверяет, что точка в пределах карты, затем читает высоту и нормаль, свойства типа поверхности через `GetGroundInfo` и количество металла в клетке metal-карты. Индексы металл-карты вычисляются делением мировых координат на `Game.metalMapSquareSize` и ограничиваются размерами карты, чтобы не выйти за границы.

## Проверка результата

1. Вызовите `DescribeMap(x, z)` из synced-гаджета (например, в `GameStart` или по `/luarules` команде) либо временно из LuaUI-виджета для координат своей карты; выведите результат через `Spring.Echo`.
2. Ожидаемо в `infolog.txt` появится строка `map=<ширина>x<высота> sq=8 height=... slope=... terrain=<имя>(<индекс>) metal=...(клетка <mx>,<mz>)`; для точки вне карты — `... is outside`.
3. Значения `Game.mapSizeX/Z` должны быть кратны `Game.squareSize`; `metal` — число в пределах карты металла.
4. В LuaUI после терраформирования/изменения металла высота/металл могут отставать от synced-состояния; сравнивайте в synced-гаджете.

## Пояснение

### Размеры и координаты

| Константа | Что содержит | Источник |
|---|---|---|
| `Game.mapSizeX`, `Game.mapSizeZ` | размеры карты в elmos (в мировых координатах OpenGL) | [`LuaConstGame.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L95) |
| `Game.squareSize` | размер клетки height/yield/type-карт (`SQUARE_SIZE`, 8 elmos); делите `mapSizeX` на него, чтобы получить `mapDims` | [`LuaConstGame.cpp#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L47) |
| `Game.metalMapSquareSize` | размер клетки metal-карты (`METAL_MAP_SQUARE_SIZE`) | [`LuaConstGame.cpp#L49`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L49) |
| `Game.mapDamage` | включена ли деформация рельефа | [`LuaConstGame.cpp#L84`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L84) |

Функции `Spring.GetMapSize`/`Spring.GetMapDimensions`/`Spring.GetMapName` в `2026.11.11` **отсутствуют**. Используйте `Game.mapSizeX/Z`, `Game.mapName` (человекочитаемое имя), `Game.mapDescription`, `Game.mapHardness`, `Game.extractorRadius`, `Game.tidal`, `Game.gravity`, `Game.waterDamage` — эти поля заполняются из `MapInfo` ([`LuaConstGame.cpp#L101`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L101)). Не выдумывайте `Spring.GetMapName`, если он не зарегистрирован в вашем билде.

### Высота и нормаль

- `Spring.GetGroundHeight(x, z)` возвращает высоту земли (для воды — отрицательную глубину дна) ([`LuaSyncedRead.cpp#L7854`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7854)).
- `Spring.GetGroundNormal(x, z, smoothed?)` возвращает `nx, ny, nz, slope`. **Важно:** в реализации третий аргумент проверяется так: `luaL_optboolean(L, 3, false) ? CGround::GetNormal(...) : CGround::GetSmoothNormal(...)`. То есть при `smoothed = true` берётся обычная нормаль (`GetNormal`), а при `false`/пропуске (по умолчанию) — сглаженная (`GetSmoothNormal`) ([`LuaSyncedRead.cpp#L7921`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7921)).
- `Spring.IsPosInMap(x, z)` возвращает `inPlayArea, inMap` — используйте перед чтением/спавном ([`LuaSyncedRead.cpp#L7809`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7809)).
- `Spring.GetGroundExtremes()` возвращает `initMin, initMax, currMin, currMax` высот карты ([`LuaSyncedRead.cpp#L8073`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8073)).

### `Spring.GetGroundInfo(x, z)`

Возвращает `ix, iz, terrainTypeIndex, name, metalExtraction, hardness, tankSpeed, kbotSpeed, hoverSpeed, shipSpeed, receiveTracks` ([`LuaSyncedRead.cpp#L7951`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7951)). Координаты `x,z` переводятся в индексы type-карты (`SQUARE_SIZE * 2`); `metalExtraction` — множитель добычи металла в этой клетке.

### Металл-карта

- `Spring.GetMetalMapSize()` возвращает `x, z` — размер metal-карты в клетках (`мир / Game.metalMapSquareSize`) ([`LuaMetalMap.cpp#L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L35)).
- `Spring.GetMetalAmount(x, z)` принимает **индексы клеток** metal-карты (не elmos) и возвращает количество металла; выход за границы обрезается/клэмпится ([`LuaMetalMap.cpp#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L47)).
- Для изменения металла в synced-коде используйте `Spring.SetMetalAmount(x, z, amount)` (см. [../lua-api/namespaces/spring.md](../lua-api/namespaces/spring.md)).

### Типы поверхности

`Spring.GetTerrainTypeData(terrainTypeInfo)` возвращает `index, name, hardness, tankSpeed, kbotSpeed, hoverSpeed, shipSpeed, receiveTracks` для типа по индексу `0..NUM_TERRAIN_TYPES-1` ([`LuaSyncedRead.cpp#L8091`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8091)). Обычно достаточно `Spring.GetGroundInfo(x, z)`, который сразу отдаёт индекс и свойства типа для клетки.

??? note "Внутреннее устройство движка (C++): карта, металл и типы"
    - `GetGroundHeight` (`LuaSyncedRead.cpp` L7859–L7864) вызывает `CGround::GetHeightReal(x, z, CLuaHandle::GetHandleSynced(L))`: synced — по synced heightmap, LuaUI — по unsynced-копии.
    - `GetGroundNormal` (`LuaSyncedRead.cpp` L7930–L7945): `luaL_optboolean(L, 3, false) ? CGround::GetNormal(x, z, synced) : CGround::GetSmoothNormal(x, z, synced)`; возвращает `normal.x, normal.y, normal.z, CGround::GetSlope(x, z, synced)`.
    - `IsPosInMap` (`L7817+`) возвращает `inPlayArea, inMap`; `GetGroundExtremes` (`8073+`) возвращает `GetInitMinHeight/GetInitMaxHeight/GetCurrMinHeight/GetCurrMaxHeight`.
    - `GetGroundInfo` (`L7966–L7987`) транслирует `x,z` в индексы type-карты делением на `SQUARE_SIZE * 2`, читает `readMap->GetTypeMapSynced()[...]` и возвращает `ix, iz, terrainTypeIndex, name, metalExtraction, hardness, tankSpeed, kbotSpeed, hoverSpeed, shipSpeed, receiveTracks`.
    - `LuaMetalMap.cpp`: `GetMetalMapSize` (`L39–L45`) возвращает `GetSizeX/GetSizeZ`; `GetMetalAmount` (`L54–L62`) вызывает `metalMap.GetMetalAmount(x, z)` (само клэмпится); `SetMetalAmount` (`L72–L81`) — `SetMetalAmount`, значение ограничивается `0..255*maxMetal` (maxMetal из `.smd`/`mapinfo.lua`).
    - `GetTerrainTypeData` (`L8102–L8110`) возвращает `PushTerrainTypeData(L, &mapInfo->terrainTypes[tti], false)` для `0 <= tti < NUM_TERRAIN_TYPES`, иначе 0 значений; `LuaConstGame.cpp` L47, L49, L84, L95, L101, L109–L115 заполняет `Game.*`.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `attempt to call field 'GetMapSize'/'GetMapName'` | Этих функций нет в `2026.11.11` | Используйте `Game.mapSizeX/Z`, `Game.mapName`, `Game.mapDescription` и другие константы `Game.*` |
| Металл читается всегда 0 или не в той точке | `GetMetalAmount` принимает индексы клеток, а не elmos | Делите `x,z` на `Game.metalMapSquareSize` и ограничивайте размерами `GetMetalMapSize()` |
| Нормаль/наклон не те, что ожидались | Название `smoothed` в API инвертировано относительно реализации | При `true` вызывается `GetNormal`, при `false`/nil — `GetSmoothNormal`; проверьте нужный вариант |
| Координаты вне карты дают странные значения | Нет проверки `IsPosInMap` | Сначала вызывайте `Spring.IsPosInMap(x, z)` и проверяйте `inMap` |
| В LuaUI высота/металл отличаются от synced | LuaUI читает unsynced-копии карты | Для точной игровой логики используйте synced-гаджет; в UI обновляйте данные по событиям/интервалу |
| `GetTerrainTypeData(i)` возвращает nil | Индекс вне `0..NUM_TERRAIN_TYPES-1` | Проверяйте диапазон или используйте `GetGroundInfo(x, z)` для клетки |

## Ограничения

- В `LuaUI` данные высот/металла могут отличаться от synced-состояния (например, после терраформирования/изменения металла), если unsynced-карта ещё не обновилась; для точной игровой логики используйте synced-гаджет.
- Координаты metal-карты и terrain-карты имеют другое разрешение, чем elmos и heightmap; не путайте elmos с индексами клеток.
- `Spring.GetGroundHeight` возвращает высоту дна под водой (отрицательную), а не уровень воды; уровень воды — `Spring.GetWaterLevel(x,z)` / `Spring.GetWaterPlaneLevel()`.
- Не кэшируйте высоты/металл навсегда: рельеф может измениться (терраформинг), металл — выработаться/измениться гаджетом.

## Связанные разделы

- [../maps/index.md](../maps/index.md) · [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md) · [../maps/map-creation.md](../maps/map-creation.md)
- [modify-terrain.md](modify-terrain.md) · [../maps/terrain-deformation.md](../maps/terrain-deformation.md) · [../lua-api/constants/game.md](../lua-api/constants/game.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedRead.cpp` L7809–L8130; `rts/Lua/LuaMetalMap.cpp` L35–L81; `rts/Lua/LuaConstGame.cpp` L47–L115.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
