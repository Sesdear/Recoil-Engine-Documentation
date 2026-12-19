# Карты Recoil Engine

Обзор подсистемы карт для тега `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Все ссылки ведут на закреплённый commit исходников.

## Что поддерживается

| Формат / сущность | Статус | Комментарий |
|---|---|---|
| SMF (`.smf`) + SMT (`.smt`) + `mapinfo.lua` | `VERIFIED_SOURCE` | Единственный поддерживаемый формат карт: `CReadMap::LoadMap` явно отклоняет `sm3`, а для остальных расширений создаёт `CSMFReadMap` ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L143-L153)). |
| SMD (`.smd`, TDF) legacy | `VERIFIED_SOURCE` | Читается через `maphelper/mapinfo.lua` → `parse_tdf_map.lua`, если в архиве карты нет `mapinfo.lua` ([MapParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L37), [parse_tdf_map.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/parse_tdf_map.lua#L188-L223)). |
| Архивы карт (`.sd7`, `.sdz`, `.sdd`, zip/7z) | `VERIFIED_SOURCE` | Карта распаковывается VFS как архив; `ArchiveScanner` ищет `mapinfo.lua`, поле `mapfile` или `.smf` ([ArchiveScanner.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L740-L798)). |
| SM3 | `UNSUPPORTED` | Удалён с Spring 95.0 ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L148-L150)). |
| Встроенный редактор/компилятор карт | `UNSUPPORTED` | В `rts/Map/Generation` есть только `CBlankMapGenerator` для генерации пустой карты по `[GAME] InitBlank=1`; редактора и конвертера исходных картинок в репозитории нет ([BlankMapGenerator.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L107-L124), [PreGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L295-L298)). |

## Компоненты загрузки

```mermaid
flowchart TD
    A[Старт-скрипт: MapName] --> B[ArchiveScanner: mapinfo.lua + mapfile]
    B --> C[VFS: архив карты]
    C --> D[CGameSetup: старт-позиции через MapParser]
    D --> E[CMapInfo: MapParser + mapinfo/maphelper]
    E --> F[CReadMap::LoadMap -> CSMFReadMap]
    F --> G[CSMFMapFile: SMFHeader, heightmap, features]
    G --> H[GetInfoMap: metal/type/grass]
    H --> I[MapDamage / MapInfo / PathManager / FeatureHandler]
```

- **`CReadMap` / `CSMFReadMap`** — базовая абстракция карты и SMF-реализация. `CSMFReadMap` читает заголовок, загружает heightmap, миникарту, текстуры, фичи, строит производные нормали, уклоны и мип-уровни ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L57-L102), [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L69-L229)).
- **`CMapInfo`** — разбирает `mapinfo.lua` (или legacy SMD через `maphelper`) и хранит параметры карты: гравитацию, жёсткость, воду, свет, атмосферу, траву, типы местности, константы QTPFS, EFX-настройки ([MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L48-L78), [MapInfo.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.h#L28-L263)).
- **`MapParser`** — обёртка LuaParser для конфигурации карты. Ищет `mapinfo.lua` в архиве карты; если его нет, берёт `maphelper/mapinfo.lua` из базового `maphelper.sdz` ([MapParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L59)). Для `.smf` вычисляется `Map.configFile = <имя>.smd` ([MapParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L24-L35)).
- **`maphelper.sdz`** — базовый архив с `maphelper/mapinfo.lua`, `parse_tdf_map.lua`, `applyopts.lua`, `setupopts.lua`, `mapdefaults.lua`, `MapOptions.lua`; автоматически добавляется как зависимость каждой карты ([ArchiveScanner.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L784-L797), [CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/CMakeLists.txt#L4-L13)).
- **MapOptions** — значения из `[GAME\MapOptions]` старт-скрипта доступны как `Spring.GetMapOptions()` / `Spring.GetMapOption(key)` ([GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L647), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1332-L1353)). Во время парсинга `mapinfo.lua` они доступны только в запущенной игре, но не в unitsync ([MapParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L47-L53)); поэтому старт-позиции не должны зависеть от MapOptions ([PreGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L301-L308)).

Подробнее см. [smf-format.md](smf-format.md), [mapinfo.md](mapinfo.md), [map-creation.md](map-creation.md).

## Базовые единицы и геометрия

| Величина | Значение | Источник |
|---|---|---|
| `SQUARE_SIZE` (эльмов на клетку heightmap) | `8` | [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L19-L24) |
| `SPRING_FOOTPRINT_SCALE` | `2` (клетка блокировки = 2 клетки heightmap = 16 эльмов) | [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L9-L17) |
| `BUILD_SQUARE_SIZE` | `16` эльмов | [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L26-L39) |
| `METAL_MAP_SQUARE_SIZE` | `16` эльмов (half-res карта) | [MetalMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.h#L13) |
| `Game.squareSize` | `8` | [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L47-L48) |
| `Game.mapX`, `Game.mapY` | `mapDims.mapx / 64`, `mapDims.mapy / 64` (1 «map unit» = 64 клетки = 512 эльмов) | [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L88-L99) |
| `Game.mapSizeX` / `Game.mapSizeZ` | `mapx * 8` / `mapy * 8` эльмов | [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L95-L98) |
| `Game.gravity` | `-mapInfo->map.gravity * GAME_SPEED^2` (эльмов/с²; внутри хранится в эльмах/кадр²) | [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L114-L116), [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L101-L103) |
| `Game.mapDamage` | `!mapDamage->Disabled()`; `false` при `notDeformable=true` или `ModOptions.DisableMapDamage=1` | [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L83-L85), [MapDamage.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32) |
| `Game.mapHardness` | `mapInfo->map.hardness` | [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L107-L108) |

## Разделы документации

- [smf-format.md](smf-format.md) — бинарный формат SMF/SMT, заголовки, смещения, проверки парсера, endianness.
- [mapinfo.md](mapinfo.md) — все поля `mapinfo.lua` (и legacy SMD), значения по умолчанию, `MapOptions`.
- [map-creation.md](map-creation.md) — практическое создание карты, структура архива, пример.
- [heightmap-terrain.md](heightmap-terrain.md) — heightmap, `CGround`, `SmoothHeightMesh`, типы местности, slope/water depth.
- [texture-maps-water-lighting.md](texture-maps-water-lighting.md) — текстуры SMF, minimap/metalmap/typemap/grassmap, вода, свет, атмосфера.
- [terrain-deformation.md](terrain-deformation.md) — взрывы, `CMapDamage`, Lua heightmap API, пределы и пересчёт.
- [features-start-positions.md](features-start-positions.md) — фичи из SMF, старт-позиции, старт-боксы.
- [terrain-boundaries.md](terrain-boundaries.md) — размеры карты, границы, лимиты объектов, требования к кратности.
- [custom-terrain.md](custom-terrain.md) — честный разбор траншей, тоннелей, мостов и многоуровневого рельефа.
- [performance.md](performance.md) — стоимость heightmap, рендера, pathfinding и советы по размерам.
- [examples/mapinfo.lua](examples/mapinfo.lua) — минимальный пример конфигурации карты.

Связанные разделы вне зоны карт: [docs/terrain/index.md](../terrain/index.md), [docs/pathfinding/movemath.md](../pathfinding/movemath.md), [docs/collision/index.md](../collision/index.md).
