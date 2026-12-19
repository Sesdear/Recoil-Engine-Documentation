# Границы карты и предельные размеры

Источники: `rts/Map/ReadMap.cpp/.h`, `MapDimensions.h`, `SMF/SMFFormat.h`, `Sim/Misc/GlobalConstants.h`, `Sim/Misc/QuadField.cpp`, `Lua/LuaConstGame.cpp`, `Lua/LuaSyncedRead.cpp`, `Sim/Units/Unit.cpp`, `Sim/Features/FeatureHandler.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Геометрия карты

- `mapDims.mapx`, `mapDims.mapy` — число клеток heightmap; `mapxp1 = mapx+1`, `mapyp1 = mapy+1` — число вершин; `hmapx = mapx>>1`, `hmapy = mapy>>1` — half-res сетка typemap/slope; `pwr2mapx/y` — `bit_ceil(mapx)` ([MapDimensions.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDimensions.h#L34-L51)).
- Мировые координаты: `x ∈ [0, mapx*8)`, `z ∈ [0, mapy*8)`; `float3::maxxpos = mapx*8 - 1`, `maxzpos = mapy*8 - 1` ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L314)).
- `IsInBounds()` проверяет `x/z` в `[0, maxxpos/maxzpos]`, `IsInMap()` дополнительно учитывает `y >= 0`? Фактически `float3` имеет `IsInMap` (проверка x/z и высоты над водой/ground?) — см. [float3.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/float3.h#L795-L830). В коде карт и юнитов вне-карты объекты обычно клампятся (`cClampInBounds`) либо удаляются/наносят урон OOB (`Unit.cpp`).
- `Spring.IsInMap(x,y,z)` возвращает `inPlayArea, inMap`; в этой версии `inPlayArea == inMap`, ограничения игровой зоны нет (комментарий в коде) ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7810-L7848)).`VERIFIED_SOURCE`.

## Размеры и кратность

| Требование | Статус проверки | Источник |
|---|---|---|
| `squareSize == 8` | жёстко проверяется `CheckHeader` | `VERIFIED_SOURCE` [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L16-L28) |
| `texelPerSquare == 8` | жёстко проверяется | `VERIFIED_SOURCE` там же |
| `tilesize == 32` | жёстко проверяется | `VERIFIED_SOURCE` там же |
| `version == 1` | жёстко проверяется | `VERIFIED_SOURCE` там же |
| `mapx`, `mapy` кратны 128 | **не проверяется** в `CheckHeader`; декларируется комментарием SMFFormat и требуется целочисленной раскладкой текстур | `VERIFIED_SOURCE` [SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L49-L51), [SMFReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L179-L184), [SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L113-L130) |
| `mapx*8`, `mapy*8` кратны `quadFieldQuadSizeInElmos` (по умолчанию 128) | assert при `quadField.Init` | `VERIFIED_SOURCE` [QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L86), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L143-L145) |
| `mapx`, `mapy` >= 1 | `Initialize` assert (`mapx != 0`), практический минимум из-за bigSquareSize | `VERIFIED_SOURCE` [MapDimensions.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDimensions.h#L34-L38) |
| `mapx`, `mapy` <= 65535 клеток | HAPFS assert; QTPFS хранит границы узлов в `unsigned short` | `VERIFIED_SOURCE` [HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L82-L85), [QTPFS/Node.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.h#L182-L190) |
| `Game.mapX/mapY` корректны | `mapx / 64` (целочисленное деление) — нужна кратность 64 | `VERIFIED_SOURCE` [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L91-L98) |

Вывод: проектируйте карты как `mapx = mapUnitsX * 64`, где `mapUnitsX` чётное (обычно 4, 8, 16, 32 map units, т.е. `mapx` 256…2048+); тогда все требования выполнены. Карты с `mapx`, не кратным 128, могут загрузиться, но раскладка `numBigTexX = mapx/128` и `tileCount` станет некорректной (`PARTIAL` — парсер не защищает от этого).

## Предельные размеры и лимиты

### Симуляция

| Лимит | Значение | Источник |
|---|---|---|
| Макс. юнитов (глобально) | `32000` (`MAX_UNITS`), ограничение на команду через `ModOptions.MaxUnits` (по умолчанию 32000) | `VERIFIED_SOURCE` [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114-L119), [GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L637) |
| Макс. фич | `32000` (`MAX_FEATURES`) | `VERIFIED_SOURCE` [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114-L116) |
| Макс. снарядов | `128000` (`MAX_PROJECTILES`) | `VERIFIED_SOURCE` там же |
| Макс. команд | `255` (`MAX_TEAMS`), игроков `251`, AI `255` | `VERIFIED_SOURCE` [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L70-L96) |
| Макс. скорость юнита | `MAX_UNIT_SPEED = 1000` эльмов/кадр (вне карты) | `VERIFIED_SOURCE` [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L129-L132) |
| Радиус сенсоров | `MAX_UNIT_SENSOR_RADIUS = 32768` эльмов | `VERIFIED_SOURCE` [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L155-L160) |
| Макс. feature types в SMF | `16384` (буфер строк `char[16384][32]`) | `VERIFIED_SOURCE` [SMFMapFile.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.h#L62), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L144-L151) |
| Длина имени feature type | 31 символ + `\0` | `VERIFIED_SOURCE` [SMFMapFile.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.h#L62) |
| `numTiles` в `.smt` | ограничено размером `tileMap`/памятью; практический предел — индексы `int32` | `VERIFIED_SOURCE` [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L115-L117) |

### Текстуры и big squares

- `numBigTexX = mapx / 128`, `numBigTexY = mapy / 128`; `tileMapSizeX = mapx / 4`; `tileCount = (mapx * mapy) / 16` ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L120-L125)).
- `CSMFGroundTextures` держит `numBigTexX * numBigTexY` текстур (по 1024×1024 с 4 мипами при `SMFTextureStreaming=false`) — память VRAM растёт как `(mapx/128)*(mapy/128)*~1.33 МБ` DXT1 (оценка: 1024×1024 DXT1 с мипами ≈ 1.33 МБ). Это ключевой практический лимит для больших карт (см. [performance.md](performance.md)). Статус оценки — `PARTIAL` (арифметика по формату).
- Пустой `minimapPtr=0` или отсутствие секции приведёт к чтению с начала файла; проверяйте наличие DXT1-секции или override `smf.minimapTex` ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L161-L190)).

### Границы по высоте и воде

- Верхняя граница высоты не проверяется парсером; `minHeight/maxHeight` — любые float. `heightScale` в файле отсутствует: диапазон задаётся `minHeight/maxHeight` (или override в `mapinfo.smf`).
- Вода — плоскость `y=0`; `voidWater`, `voidGround` меняют только рендер/видимость ([Ground.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L920-L921)).
- Юниты/фичи за пределами карты: `CUnit::Move`/`SetUnitPosition` клампят позиции для большинства операций, но `MoveCtrl`/`SetUnitPosition` 3D могут вынести за границы; самолёты могут покидать карту при `allowAirPlanesToLeaveMap` (modrule, по умолчанию `true`) ([ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L32), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L225), [HoverAirMoveType.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L877)).

## Практические рекомендации по размерам

- **2–8 map units** (128–512 клеток, 1–4 км): тесты, малые арены; `numBigTex` = 1×1 … 4×4, отличная производительность pathfinding.
- **8–16 map units** (512–1024 клеток): типовые RTS-карты; учитывайте, что снимок heightmap-памяти и QTPFS-слоёв растёт как `N²`.
- **32 map units** (2048 клеток): большие карты; `numBigTex` = 16×16 (256 big-текстур, ~340 МБ VRAM без стриминга — оценка `PARTIAL`), pathfinding и LOS становятся основным узким местом. Используйте `SMFTextureStreaming=1` для экономии VRAM ([SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L46-L47)).
- **> 32 map units**: технически возможно до 16-битных координат (65k клеток = ~524 км теоретически), но не проверено и непрактично: память, QTPFS-узлы, время загрузки/поиска путей; статус `PARTIAL`/не рекомендуется.
- `mapinfo.pfs.qtpfsConstants` и modrule `pathFinderSystem` позволяют смягчить pathfinding на больших картах, но не устраняют квадратичный рост памяти heightmap/LOS ([MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L460-L480), [ModInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L145)).
