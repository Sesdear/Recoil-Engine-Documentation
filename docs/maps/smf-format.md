# Бинарный формат SMF / SMT

Спецификация по `rts/Map/SMF/SMFFormat.h`, `SMFMapFile.cpp/.h`, `SMFReadMap.cpp`, `SMFGroundTextures.cpp` для pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

> Статус: `VERIFIED_SOURCE` для всех структур и проверок, если не указано иное. Формат документирован комментариями в `SMFFormat.h`, но фактическое поведение важно сверять с кодом чтения: часть полей и проверок в комментариях не совпадает с реализацией (отмечено ниже).

## Общая структура `.smf`

Файл состоит из 80-байтного `SMFHeader`, затем `numExtraHeaders` расширенных заголовков, затем произвольных секций данных, на которые ссылаются смещения (offsets). Порядок секций не обязан совпадать с порядком полей заголовка: парсер использует `seek` по указателям ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L36-L70), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L97-L135)).

```mermaid
flowchart LR
    H[SMFHeader 80 байт] --> EH[ExtraHeader 1..N]
    EH --> D1[секции по offsets]
    D1 --> HM[heightmap: uint16 x (mapx+1)*(mapy+1)]
    D1 --> TM[typeMap: uint8 x mapx/2*mapy/2]
    D1 --> TL[tilesPtr: MapTileHeader + tile files + tile index map]
    D1 --> MM[minimap: DXT1 1024x1024 + 8 mip = 699048 байт]
    D1 --> MET[metalMap: uint8 x mapx/2*mapy/2]
    D1 --> FT[featurePtr: MapFeatureHeader + names + MapFeatureStruct]
```

## Endianness

Все целые и float в SMF/SMT хранятся в **little-endian** (родной порядок для x86/Windows). На big-endian платформах `swabWord/swabDWord/swabFloat` меняют байты; на little-endian они пустые ([byteorder.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/byteorder.h#L21-L40), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L273-L312)). Строки — ASCII/UTF-8 без длины, с завершающим `\0` (для фич — ограничение 32 байта на строку, [SMFMapFile.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.h#L62)).

## `SMFHeader` (80 байт)

Структура из [SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L43-L70); порядок чтения — [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L293-L313).

| Смещение | Размер | Тип | Поле | Смысл / ограничения |
|---:|---:|---|---|---|
| 0 | 16 | `char[16]` | `magic` | Должно быть `"spring map file\0"`. Проверка `strcmp(h.magic, "spring map file") == 0` требует нулевого терминатора внутри 16 байт ([SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L16-L27)). |
| 16 | 4 | `int32` | `version` | Проверяется строго `== 1`. |
| 20 | 4 | `int32` | `mapid` | Произвольный идентификатор/GUID; парсером не проверяется и не используется для логики. |
| 24 | 4 | `int32` | `mapx` | Число клеток heightmap по X. Комментарий требует кратности 128, но `CheckHeader` этого **не проверяет** ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L49-L50), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L16-L27)). Мир по X: `mapx * 8` эльмов. |
| 28 | 4 | `int32` | `mapy` | Число клеток heightmap по Z (в коде часто называется `mapy`, а Lua-поле — `mapSizeZ`). Аналогично требует кратности 128 по комментарию. |
| 32 | 4 | `int32` | `squareSize` | Проверяется `== 8` (эльмов на клетку). |
| 36 | 4 | `int32` | `texelPerSquare` | Проверяется `== 8` (текселов на клетку). |
| 40 | 4 | `int32` | `tilesize` | Проверяется `== 32` (текселов в стороне тайла). |
| 44 | 4 | `float32` | `minHeight` | Высота, которой соответствует значение heightmap `0`; может быть переопределена `mapinfo.smf.minHeight`. |
| 48 | 4 | `float32` | `maxHeight` | Высота, которой соответствует `0xffff` (фактически `min + u16*(max-min)/65536`); может быть переопределена `mapinfo.smf.maxHeight`. |
| 52 | 4 | `int32` | `heightmapPtr` | Абсолютное смещение к массиву `uint16[(mapy+1)*(mapx+1)]`. |
| 56 | 4 | `int32` | `typeMapPtr` | Абсолютное смещение к `uint8[(mapy/2)*(mapx/2)]` (индексы типов местности). |
| 60 | 4 | `int32` | `tilesPtr` | Абсолютное смещение к `MapTileHeader` и данным тайлов. |
| 64 | 4 | `int32` | `minimapPtr` | Абсолютное смещение к DXT1-миникарте (699048 байт), если не задан override `mapinfo.smf.minimapTex`. |
| 68 | 4 | `int32` | `metalmapPtr` | Абсолютное смещение к `uint8[(mapy/2)*(mapx/2)]` (металл, 0..255). |
| 72 | 4 | `int32` | `featurePtr` | Абсолютное смещение к `MapFeatureHeader`. |
| 76 | 4 | `int32` | `numExtraHeaders` | Число расширенных заголовков, идущих сразу после `SMFHeader` (начиная с байта 80). |

### Что реально проверяет `CheckHeader`

Проверяются только: `version == 1`, `tilesize == 32`, `texelPerSquare == 8`, `squareSize == 8`, `magic == "spring map file"` ([SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L16-L28)). Размеры карты, корректность смещений, `minHeight/maxHeight`, размеры секций и `numExtraHeaders` в `CheckHeader` не валидируются. Поэтому неверные размеры/смещения приводят к ошибкам позже (исключения `content_error`, assert'ы, чтение мусора), а не к чистому отказу заголовка.

## Heightmap

- Размер: `(mapy + 1) * (mapx + 1)` значений `uint16`, row-major по Z, внутри строки по X: индекс `z * (mapx+1) + x` ([SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L97-L110), [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L253-L255)).
- В углах сетки хранятся вершины (corner heightmap), клетка `mapx × mapy` образует два треугольника; `CGround` интерполирует именно по диагонали top-left → bottom-right ([Ground.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71)).
- Преобразование в float: `height = minHgt + uint16 * (maxHgt - minHgt) / 65536.0f`; `minHgt/maxHgt` берутся из `mapinfo.smf.minHeight/maxHeight`, если ключи заданы, иначе из заголовка ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L133-L158)). Знаменатель именно `65536`, поэтому `0xffff` даёт чуть меньше `maxHeight`.
- Сырой массив хранится в `mapFileHeightMap`, неизменяемая копия на старте — `originalHeightMap`, рабочая — `cornerHeightMapSynced/Unsynced` ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L305-L419)).

## TypeMap (типы местности)

- `mapx/2 × mapy/2` байт, по одному байту на блок 2×2 клеток heightmap (16×16 эльмов). Индекс `tz * hmapx + tx`, где `hmapx = mapx >> 1` ([SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L193-L203), [MapDimensions.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDimensions.h#L39-L51)).
- Значения `0..255` индексируют `mapInfo->terrainTypes`; при отсутствии/неверных размерах typemap движок пишет warning и оставляет тип 0 ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L172-L180)).
- Может быть переопределён текстурой `mapinfo.smf.typemapTex` (grayscale, те же размеры, иначе предупреждение и чтение SMF) ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L924-L970)).
- При деформации карты `slopeMap` и типы влияют на скорость движения через `CMoveMath::GetPosSpeedMod` ([MoveMath.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveMath/MoveMath.cpp#L81-L105)).

## Tiles: `tilesPtr` и `.smt`

В `tilesPtr` находится `MapTileHeader` (8 байт): `int32 numTileFiles; int32 numTiles` ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L125-L138), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L333-L338)). Далее для каждого tile-файла:

1. `int32 numSmallTiles` — сколько тайлов берётся из этого `.smt`;
2. zero-terminated строка имени файла (читается `ReadString` до первого `\0`; буфер 256 байт, но запись должна содержать `\0`) ([SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L132-L145), [FileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileHandler.cpp#L195-L211)).

После списка файлов идёт `int32 tileCount` индексов тайлов, где `tileCount = (mapx * mapy) / 16 = (mapx/4) * (mapy/4)` ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L113-L130), [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L178-L182)). Индексы little-endian (`swabDWordInPlace`). Индекс тайла для тексельной координаты: `tileMap[tileY * tileMapSizeX + tileX]`, где `tileMapSizeX = mapx / 4`; каждая запись покрывает 4×4 клетки heightmap (32×32 эльма) и 32×32 тексела ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L120-L125), [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L517-L543)).

### `.smt` (`TileFileHeader`, 32 байта)

| Смещение | Размер | Тип | Поле | Проверка |
|---:|---:|---|---|---|
| 0 | 16 | `char[16]` | `magic` | `"spring tilefile\0"` |
| 16 | 4 | `int32` | `version` | `== 1` |
| 20 | 4 | `int32` | `numTiles` | Не проверяется этим кодом (число тайлов берётся из списка файлов в SMF) |
| 24 | 4 | `int32` | `tileSize` | `== 32` |
| 28 | 4 | `int32` | `compressionType` | `== 1` (DXT1) |

Структура и проверки: [SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L176-L184), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L340-L348), [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L162-L176).

Каждый тайл — 32×32 DXT1 с 4 мип-уровнями: **680 байт** (`512 + 128 + 32 + 8`) ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L28), [SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L169-L174)). Если драйвер не поддерживает S3TC, но поддерживает ETC2, движок на лету пережимает тайлы в ETC1-совместимый формат ([SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L185-L195), [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L291-L320)).

Поиск `.smt`: берётся `<каталог SMF>/<имя из SMF>`, а если `mapinfo.smf.smtFileName0..N` задан и число имён совпадает с `numTileFiles`, имена из SMF игнорируются и используются значения из `mapinfo` ([SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L121-L150), [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L420-L430)). Если `.smt` не найден, все его тайлы заполняются `0xaa` (красный цвет) без падения ([SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L151-L160)).

## Миникарта

- Секция `minimapPtr` — `MINIMAP_SIZE = 699048` байт: DXT1 1024×1024 (mip 0) и 8 последующих мип-уровней (512, 256, 128, 64, 32, 16, 8, 4) ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L30-L33), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L70-L93)).
- Размер каждого mip `((mipsize + 3) / 4)^2 * 8`; mip 0: `1024*1024/2 = 524288` байт.
- Загрузка: если в `mapinfo.smf.minimapTex` задана обычная текстура и она успешно грузится, SMF-миникарта не используется; иначе читаются 699048 байт и загружаются 9 уровней `GL_COMPRESSED_RGBA_S3TC_DXT1_EXT` ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L161-L190)). Обратите внимание: `CBlankMapGenerator` выставляет `minimapPtr = 0` и не пишет секцию миникарты; для настоящей карты либо пишите корректную DXT1-секцию, либо задавайте `smf.minimapTex` ([BlankMapGenerator.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L188-L194)).
- Unitsync умеет читать отдельные mip-уровни миникарты напрямую (`ReadMinimap(std::vector<uint8_t>&, miplevel)`) ([SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L77-L93), [unitsync.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L909)).

## MetalMap

- `mapx/2 × mapy/2` байт, один байт на блок 2×2 клеток (16×16 эльмов); `MetalMap` умножает значение на `mapInfo->map.maxMetal` ([ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L158-L170), [MetalMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.cpp#L29-L52), [MetalMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.cpp#L76-L83)).
- Может быть переопределён `mapinfo.smf.metalmapTex` (grayscale-картинка тех же размеров); `spring.GetMetalAmount(x,z)` работает в координатах metalmap-квадратов 16 эльмов (`Game.metalMapSquareSize`), максимум `255 * maxMetal` ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L924-L970), [LuaMetalMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L47-L81)).

## Features в SMF

`featurePtr` указывает на `MapFeatureHeader { int32 numFeatureType; int32 numFeatures; }`, затем идёт `numFeatureType` строк (каждая до 32 байт с `\0`, иначе исключение), затем `numFeatures` структур `MapFeatureStruct` по 24 байта ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L140-L167), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L138-L182)).

| Поле `MapFeatureStruct` | Тип | Что делает движок |
|---|---|---|
| `featureType` | `int32` | Индекс в массиве имён; имя ищется в `FeatureDefs` игры или создаётся дефолтный `treetype*`/`geovent*` ([FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L227-L259)). |
| `xpos`, `zpos` | `float32` | Мировые координаты X/Z. |
| `ypos` | `float32` | **Игнорируется** при загрузке: `LoadFeaturesFromMap` вычисляет Y как `CGround::GetHeightReal(x,z)` ([FeatureHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64-L103)). |
| `rotation` | `float32` | Приводится к `short int` (единицы 1/65536 оборота) и передаётся как `FACING_SOUTH` + rotation. |
| `relativeSize` | `float32` | Внутренний `MapFeatureInfo` его не хранит и не использует; пишите `1`. |

## Extra headers

Сразу после `SMFHeader` (смещение 80) идут `numExtraHeaders` записей `ExtraHeader { int32 size; int32 type; }` ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L72-L114)).

- Для **любого типа**, кроме `MEH_Vegetation (1)`, читатель пропускает `size - 8` байт после 8-байтного заголовка, т.е. `size` трактуется как полный размер блока вместе с 8-байтным `ExtraHeader` ([SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L239-L267)).
- Для `MEH_Vegetation` сразу после 8-байтного заголовка читается `int32 pos` — абсолютное смещение к массиву `uint8[mapx/4 * mapy/4]` (значения: `0` = нет травы, `1` = трава, остальное не определено) ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L86-L105), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L254-L261)).
- `MEH_None` (0) в игре не используется; общий смысл — `size` включает заголовок. Учтите расхождение: `CBlankMapGenerator` записывает `vegHeader.size = sizeof(int) = 4`, хотя фактический блок содержит 4 байта заголовка + 4 байта offset и читатель для не-vegetation типов вычел бы 8; для vegetation это не мешает, т.к. читается только `pos` ([BlankMapGenerator.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L159-L181)).

## Проверка размеров и «кратность 128»

- `SMFFormat.h` комментирует: `mapx` и `mapy` «Must be divisible by 128», `squareSize=8`, `texelPerSquare=8`, `tilesize=32` ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L49-L58)).
- Фактически `CheckHeader` проверяет только последние три (`squareSize`, `texelPerSquare`, `tilesize`) и версию/магию; `mapx/mapy` не валидируются там.
- От кратности зависит целочисленная арифметика: `numBigTexX = mapx / 128`, `tileMapSizeX = mapx / 4`, `tileCount = mapx*mapy/16`, `hmapx = mapx >> 1`, а также `CSMFGroundTextures` индексирует текстуры как `numBigTexX = mapx / bigSquareSize` при `bigSquareSize = 32 * 4 = 128` ([SMFReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L179-L183), [SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L113-L130), [MapDimensions.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDimensions.h#L34-L50)).
- `CQuadField` требует, чтобы `mapx * 8` и `mapy * 8` делились на `quadFieldQuadSizeInElmos` (по умолчанию 128, т.е. кратность 16 клеток) ([QuadField.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/QuadField.cpp#L74-L86)).
- Практический вывод: делайте `mapx` и `mapy` кратными 128 (карты в «map units» кратны 2×2); `mapx = mapUnitsX * 64` для стандартных размеров из `Game.mapX`.

## Ограничения по размерам

- Жёсткой проверки максимального размера в `CheckHeader` нет. Косвенные ограничения: `HAPFS` хранит координаты узлов в `ushort2` и делает `assert(mapDims.mapx <= 0xFFFFU && mapDims.mapy <= 0xFFFFU)` ([HAPFS/PathManager.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L82-L85)); QTPFS использует `unsigned short` для границ узлов ([QTPFS/Node.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.h#L182-L190)); память и производительность резко растут квадратично (подробнее в [performance.md](performance.md)).
- Общие лимиты сущностей (не зависят от размера карты): `MAX_UNITS = 32000`, `MAX_FEATURES = 32000`, `MAX_PROJECTILES = 128000` ([GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114-L116)).

## Типичные ошибки формата

| Симптом | Причина | Статус |
|---|---|---|
| `corrupt header (v=... ts=... tps=... ss=...)` | Неверная версия/магия/размеры тайла/`squareSize`/`texelPerSquare` | `VERIFIED_SOURCE` [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L31-L54) |
| Красная/мусорная миникарта | `minimapPtr` не указывает на DXT1-секцию 699048 байт, либо файл меньше | `PARTIAL` (проверки размера нет, [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L70-L75)) |
| Все тайлы красные | `.smt` не найден (заполнение `0xaa`) | `VERIFIED_SOURCE` [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L151-L160) |
| Фича висит на земле, игнорируя `ypos` | `ypos` не читается в `LoadFeaturesFromMap` | `VERIFIED_SOURCE` [FeatureHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L88) |
| «excess feature-types defined» | `numFeatureType > 16384` (буфер `char[16384][32]`) | `VERIFIED_SOURCE` [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L144-L151) |
