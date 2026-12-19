# Границы карты и предельные размеры

Страница описывает геометрию карты, требования к кратности размеров и предельные лимиты Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Сначала — практические рекомендации и проверка, затем — таблицы требований/лимитов и технические подробности.

## Что это такое

- `mapDims.mapx`, `mapDims.mapy` — число клеток heightmap; `mapxp1 = mapx+1`, `mapyp1 = mapy+1` — число вершин; `hmapx = mapx>>1`, `hmapy = mapy>>1` — half-res сетка typemap/slope; `pwr2mapx/y` — `bit_ceil(mapx)`.
- Мировые координаты: `x ∈ [0, mapx*8)`, `z ∈ [0, mapy*8)`; `float3::maxxpos = mapx*8 - 1`, `maxzpos = mapy*8 - 1`.
- 1 map unit = 64 клетки heightmap = 512 эльмов.

## Зачем это нужно

Неверный размер карты приводит к:

- поломанной раскладке big-текстур (`numBigTexX = mapx / 128`, `tileCount = mapx*mapy/16`);
- assert'ам `QuadField::Init` (размеры карты в эльмах должны делиться на размер квада);
- некорректным `Game.mapX/mapY` (целочисленное деление на 64);
- резкому росту памяти и времени загрузки (квадратично стороне карты).

## Практическая реализация

### Рекомендуемые размеры

Проектируйте карты как `mapx = mapUnitsX * 64`, где `mapUnitsX` чётное (обычно 2, 4, 8, 16, 32 map units; `mapx` = 128, 256, 512, 1024, 2048). Тогда все требования выполнены.

| Карта (map units) | `mapx = mapy` клеток | Мир (эльмы) | Комментарий |
|---|---:|---:|---|
| 2×2 | 128 | 1024×1024 | Минимум для тестов; `bigTex` 1×1 |
| 4×4 | 256 | 2048×2048 | Учебные/малые арены |
| 8×8 | 512 | 4096×4096 | Типовые небольшие RTS-карты |
| 16×16 | 1024 | 8192×8192 | Комфортные стандартные карты |
| 32×32 | 2048 | 16384×16384 | Большие карты; pathfinding/LOS — узкое место |
| 64×64 | 4096 | 32768×32768 | Экспериментально; память ~1.6+ ГБ только на heightmap/нормали (`PARTIAL`) |

### Проверка в игре

```lua
Spring.Echo(("map: %dx%d cells, %dx%d map units, world %dx%d elmos")
    :format(Game.mapSizeX / Game.squareSize, Game.mapSizeZ / Game.squareSize,
            Game.mapX, Game.mapY, Game.mapSizeX, Game.mapSizeZ))

Spring.Echo(("World size: %d x %d elmos")
    :format(Game.mapSizeX, Game.mapSizeZ))
```

Проверка в игре:

1. `Game.mapX`/`Game.mapY` должны быть целыми (без потерь от деления), `Game.mapSizeX = mapx * 8`, `Game.mapSizeZ = mapy * 8`.
2. `Spring.IsPosInMap(x, z)` принимает мировые координаты X/Z и возвращает `inPlayArea, inMap`; в этой версии `inPlayArea == inMap`, ограничения игровой зоны нет (комментарий в коде). `VERIFIED_SOURCE`.
3. Загрузка большой карты не должна падать с assert'ами `QuadField`/HAPFS; следите за `Loading Map (X MB)` в логе.

## Размеры и кратность

| Требование | Статус проверки | Источник |
|---|---|---|
| `squareSize == 8` | жёстко проверяется `CheckHeader` | `VERIFIED_SOURCE` (`SMFMapFile.cpp`) |
| `texelPerSquare == 8` | жёстко проверяется | `VERIFIED_SOURCE` |
| `tilesize == 32` | жёстко проверяется | `VERIFIED_SOURCE` |
| `version == 1` | жёстко проверяется | `VERIFIED_SOURCE` |
| `mapx`, `mapy` кратны 128 | **не проверяется** в `CheckHeader`; декларируется комментарием `SMFFormat` и требуется целочисленной раскладкой текстур | `VERIFIED_SOURCE` |
| `mapx*8`, `mapy*8` кратны `quadFieldQuadSizeInElmos` (по умолчанию 128) | assert при `quadField.Init` | `VERIFIED_SOURCE` |
| `mapx`, `mapy >= 1` | `Initialize` assert (`mapx != 0`), практический минимум из-за `bigSquareSize` | `VERIFIED_SOURCE` |
| `mapx`, `mapy <= 65535` клеток | HAPFS assert; QTPFS хранит границы узлов в `unsigned short` | `VERIFIED_SOURCE` |
| `Game.mapX/mapY` корректны | `mapx / 64` (целочисленное деление) — нужна кратность 64 | `VERIFIED_SOURCE` |

Вывод: проектируйте карты как `mapx = mapUnitsX * 64`, где `mapUnitsX` чётное (обычно 4, 8, 16, 32 map units, т.е. `mapx` 256…2048+); тогда все требования выполнены. Карты с `mapx`, не кратным 128, могут загрузиться, но раскладка `numBigTexX = mapx/128` и `tileCount` станет некорректной (`PARTIAL` — парсер не защищает от этого).

## Предельные размеры и лимиты

### Симуляция

| Лимит | Значение | Источник |
|---|---|---|
| Макс. юнитов (глобально) | `32000` (`MAX_UNITS`), ограничение на команду через `ModOptions.MaxUnits` (по умолчанию 32000) | `VERIFIED_SOURCE` |
| Макс. фич | `32000` (`MAX_FEATURES`) | `VERIFIED_SOURCE` |
| Макс. снарядов | `128000` (`MAX_PROJECTILES`) | `VERIFIED_SOURCE` |
| Макс. команд | `255` (`MAX_TEAMS`), игроков `251`, AI `255` | `VERIFIED_SOURCE` |
| Макс. скорость юнита | `MAX_UNIT_SPEED = 1000` эльмов/кадр (вне карты) | `VERIFIED_SOURCE` |
| Радиус сенсоров | `MAX_UNIT_SENSOR_RADIUS = 32768` эльмов | `VERIFIED_SOURCE` |
| Макс. feature types в SMF | `16384` (буфер строк `char[16384][32]`) | `VERIFIED_SOURCE` |
| Длина имени feature type | 31 символ + `\0` | `VERIFIED_SOURCE` |
| `numTiles` в `.smt` | ограничено размером `tileMap`/памятью; практический предел — индексы `int32` | `VERIFIED_SOURCE` |

### Текстуры и big squares

- `numBigTexX = mapx / 128`, `numBigTexY = mapy / 128`; `tileMapSizeX = mapx / 4`; `tileCount = (mapx * mapy) / 16`.
- `CSMFGroundTextures` держит `numBigTexX * numBigTexY` текстур (по 1024×1024 с 4 мипами при `SMFTextureStreaming = false`) — память VRAM растёт как `(mapx/128)*(mapy/128)*~0.664 МиБ` DXT1 (оценка: 1024×1024 DXT1 с 4 мипами ≈ 0.664 МиБ = 680 КБ). Это ключевой практический лимит для больших карт (см. [performance.md](performance.md)). Статус оценки — `PARTIAL` (арифметика по формату).
- Пустой `minimapPtr = 0` или отсутствие секции приведёт к чтению с начала файла; проверяйте наличие DXT1-секции или override `smf.minimapTex`.

### Границы по высоте и воде

- Верхняя граница высоты не проверяется парсером; `minHeight/maxHeight` — любые `float`. `heightScale` в файле отсутствует: диапазон задаётся `minHeight/maxHeight` (или override в `mapinfo.smf`).
- Вода — плоскость `y = 0`; `voidWater`, `voidGround` меняют только рендер/видимость.
- Юниты/фичи за пределами карты: `CUnit::Move`/`SetUnitPosition` клампят позиции для большинства операций, но `MoveCtrl`/`SetUnitPosition` 3D могут вынести за границы; самолёты могут покидать карту при `allowAirPlanesToLeaveMap` (modrule, по умолчанию `true`).

## Практические рекомендации по размерам

- **2–8 map units** (128–512 клеток, 1–4 км): тесты, малые арены; `numBigTex` = 1×1 … 4×4, отличная производительность pathfinding.
- **8–16 map units** (512–1024 клеток): типовые RTS-карты; учитывайте, что снимок heightmap-памяти и QTPFS-слоёв растёт как `N²`.
- **32 map units** (2048 клеток): большие карты; `numBigTex` = 16×16 (256 big-текстур, ~170 МБ VRAM без стриминга — оценка `PARTIAL`), pathfinding и LOS становятся основным узким местом. Используйте `SMFTextureStreaming=1` для экономии VRAM.
- **> 32 map units**: технически возможно до 16-битных координат (65k клеток = ~524 км теоретически), но не проверено и непрактично: память, QTPFS-узлы, время загрузки/поиска путей; статус `PARTIAL`/не рекомендуется.
- `mapinfo.pfs.qtpfsConstants` и modrule `pathFinderSystem` позволяют смягчить pathfinding на больших картах, но не устраняют квадратичный рост памяти heightmap/LOS.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Текстуры/индексы тайлов «съезжают», `numBigTexX` дробный | `mapx`/`mapy` не кратны 128; `CheckHeader` это не проверяет | Сделайте `mapx = mapUnitsX * 64` с чётным `mapUnitsX` (кратно 128) |
| Assert при загрузке `QuadField::Init` | `mapx*8` или `mapy*8` не делится на `quadFieldQuadSizeInElmos` (128) | Приведите размеры карты к кратности 16 клеток (128 эльмов) или измените modrule |
| `Game.mapX` меньше ожидаемого | `mapx` не кратен 64; целочисленное деление `/64` | Используйте `mapx`, кратный 64 (лучше 128) |
| Падение/assert HAPFS на огромной карте | `mapx`/`mapy` > 65535 клеток (16-битные координаты узлов) | Уменьшите карту; проверьте лимиты QTPFS/HAPFS |
| `excess feature-types defined` при загрузке SMF | `numFeatureType > 16384` | Сократите число типов фич; помните про лимит имени 31 символ |
| Карта грузится, но миникарта мусорная | `minimapPtr = 0`/невалидная секция — читается с начала файла | Задайте `smf.minimapTex` или корректную DXT1-секцию 699048 байт |
| Самолёты улетают за карту/юниты выходят за границы | `allowAirPlanesToLeaveMap` (default `true`) или `MoveCtrl`/`SetUnitPosition` 3D | Настройте modrule/ограничивайте позиции в Lua |
| `Spring.IsPosInMap(x, z)` возвращает `inPlayArea == inMap` | Ограничения игровой зоны нет (`inPlayArea == inMap`) | Не ожидайте отдельной play area; передавайте X/Z, а не XYZ |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Размерности:** `MapDimensions.h#L34-L51` (`mapx/mapy`, `mapxp1/mapyp1`, `hmapx/hmapy`, `pwr2mapx/y`); `ReadMap.cpp#L305-L314` (`maxxpos/maxzpos`, `boundingRadius`); `float3.h#L795-L830` (`IsInMap`).
    - **Проверки SMF:** `SMFMapFile.cpp#L16-L28` (`version`, `tilesize`, `texelPerSquare`, `squareSize`, `magic`); `SMFFormat.h#L49-L51` (комментарий о кратности 128); `SMFReadMap.cpp#L113-L130`, `SMFReadMap.h#L179-L184` (`numBigTexX`, `tileMapSizeX`, `tileCount`).
    - **QuadField:** `QuadField.cpp#L74-L86` (assert делимости `mapx*8` на `quadFieldQuadSizeInElmos`, default 128).
    - **Pathfinding:** `HAPFS/PathManager.cpp#L82-L85` (assert `mapx/mapy <= 0xFFFF`), `QTPFS/Node.h#L182-L190` (unsigned short границы узлов).
    - **Лимиты:** `GlobalConstants.h#L70-L160` (`MAX_TEAMS=255`, `MAX_UNITS=32000`, `MAX_FEATURES=32000`, `MAX_PROJECTILES=128000`, `MAX_UNIT_SPEED=1000`, `MAX_UNIT_SENSOR_RADIUS=32768`); `GameSetup.cpp#L637` (`ModOptions.MaxUnits`); `SMFMapFile.h#L62`/`SMFMapFile.cpp#L144-L151` (`char[16384][32]`, exception).
    - **Отрисовка:** `SMFGroundTextures.cpp#L46-L47`, `#L590-L628` (4 мипа на big-square, `SMFTextureStreaming`); `SMFReadMap.cpp#L161-L190` (миникарта/override).
    - **Выход за границы:** `ModInfo.cpp#L32`, `#L225` (`allowAirPlanesToLeaveMap`), `HoverAirMoveType.cpp#L877`; `LuaSyncedRead.cpp#L7810-L7848` (`IsPosInMap`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Map/ReadMap.cpp/.h`, `MapDimensions.h`, `SMF/SMFFormat.h`, `Sim/Misc/GlobalConstants.h`, `Sim/Misc/QuadField.cpp`, `Lua/LuaConstGame.cpp`, `Lua/LuaSyncedRead.cpp`, `Sim/Units/Unit.cpp`, `Sim/Features/FeatureHandler.cpp`, `Sim/Path/HAPFS/PathManager.cpp`, `Sim/Path/QTPFS/Node.h`, `Map/SMF/SMFReadMap.cpp/.h`, `SMFGroundTextures.cpp`; ссылки на строки — в C++-блоке выше.

    Статус: проверяемые требования и лимиты — `VERIFIED_SOURCE`; численные оценки памяти/VRAM — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Game/GameSetup.cpp#L637`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L637)
    - [`rts/Lua/LuaConstGame.cpp#L91-L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L91-L98)
    - [`rts/Lua/LuaSyncedRead.cpp#L7810-L7848`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7810-L7848)
    - [`rts/Map/Ground.h#L23-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)
    - [`rts/Map/MapDimensions.h#L34-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDimensions.h#L34-L38)
    - [`rts/Map/MapDimensions.h#L34-L51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDimensions.h#L34-L51)
    - [`rts/Map/MapInfo.cpp#L460-L480`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L460-L480)
    - [`rts/Map/ReadMap.cpp#L305-L314`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L314)
    - [`rts/Map/ReadMap.cpp#L920-L921`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L920-L921)
    - [`rts/Map/SMF/SMFFormat.h#L49-L51`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L49-L51)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L115-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L115-L117)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L46-L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L46-L47)
    - [`rts/Map/SMF/SMFMapFile.cpp#L144-L151`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L144-L151)
    - [`rts/Map/SMF/SMFMapFile.cpp#L16-L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L16-L28)
    - [`rts/Map/SMF/SMFMapFile.h#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.h#L62)
    - [`rts/Map/SMF/SMFReadMap.cpp#L113-L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L113-L130)
    - [`rts/Map/SMF/SMFReadMap.cpp#L120-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L120-L125)
    - [`rts/Map/SMF/SMFReadMap.cpp#L161-L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L161-L190)
    - [`rts/Map/SMF/SMFReadMap.h#L179-L184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L179-L184)
    - [`rts/Sim/Misc/GlobalConstants.h#L114-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114-L116)
    - [`rts/Sim/Misc/GlobalConstants.h#L114-L119`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114-L119)
    - [`rts/Sim/Misc/GlobalConstants.h#L129-L132`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L129-L132)
    - [`rts/Sim/Misc/GlobalConstants.h#L155-L160`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L155-L160)
    - [`rts/Sim/Misc/GlobalConstants.h#L70-L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L70-L96)
    - [`rts/Sim/Misc/ModInfo.cpp#L131-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L131-L145)
    - [`rts/Sim/Misc/ModInfo.cpp#L143-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L143-L145)
    - [`rts/Sim/Misc/ModInfo.cpp#L225`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L225)
    - [`rts/Sim/Misc/ModInfo.cpp#L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L32)
    - [`rts/Sim/Misc/QuadField.cpp#L74-L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L86)
    - [`rts/Sim/MoveTypes/HoverAirMoveType.cpp#L877`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/HoverAirMoveType.cpp#L877)
    - [`rts/Sim/Path/HAPFS/PathManager.cpp#L82-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L82-L85)
    - [`rts/Sim/Path/QTPFS/Node.h#L182-L190`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.h#L182-L190)
    - [`rts/System/float3.h#L795-L830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/float3.h#L795-L830)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт.
- [performance.md](performance.md) — подробный разбор памяти и производительности.
- [smf-format.md](smf-format.md) — бинарный формат SMF/SMT.
- [mapinfo.md](mapinfo.md) — параметры карты.
- [features-start-positions.md](features-start-positions.md) — фичи и старт-позиции.

## Следующий шаг

[Производительность карт →](performance.md)
