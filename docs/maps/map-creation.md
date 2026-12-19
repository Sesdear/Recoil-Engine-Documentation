# Создание карты с нуля

Практическое руководство по сборке карты для Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Вы узнаете, какие файлы нужны в архиве карты, как сгенерировать минимальную плоскую карту Python-скриптом, как подключить её и проверить в игре. Утверждения о форматах и загрузке — `VERIFIED_SOURCE`; пример генератора — `PARTIAL` (иллюстрация, не проверялся запуском в этой среде).

## Что это такое

Карта — архив (`*.sd7`, `*.sdz`, `*.sdd`), содержащий:

- `mapinfo.lua` — метаданные и конфигурация карты;
- `maps/generated.smf` — геометрия, heightmap, typeMap, metalMap, тайлы, миникарта, фичи;
- `maps/generated.smt` — тайловые текстуры поверхности;
- опционально дополнительные текстуры (`bitmaps/...` или `maps/...`).

## Зачем это нужно

Своя карта нужна, чтобы тестировать мод на контролируемом рельефе (плоская арена, вода, узкий проход) или сделать карту для релиза. В репозитории движка нет редактора карт, поэтому минимальную карту проще всего собрать скриптом по бинарному контракту SMF/SMT.

## Практическая реализация

### Шаг 0. Структура архива

```text
<имя карты>.sd7 (zip/7z) или <имя карты>.sdd/
├── mapinfo.lua              # обязательно: метаданные + конфигурация
├── maps/
│   ├── generated.smf        # геометрия, heightmap, typeMap, metalMap, tiles, minimap, features
│   └── generated.smt        # тайлы текстуры (32×32 DXT1, 4 mip, 680 байт/тайл)
└── bitmaps/ или maps/...    # опционально: detailTex, splat-текстуры, minimapTex и т.д.
```

- `ArchiveScanner` читает `mapinfo.lua` (поля `name`, `version`, `description`, `mapfile`, `modtype`, `depend`), затем ищет `.smf`; без `mapfile` движок сканирует архив и предупреждает о медленной загрузке.
- `modtype` для карты — `3` (в шаблоне движка).
- Имя SMF-файла лучше указывать в `mapinfo.lua`: `mapfile = "maps/generated.smf"`.

### Шаг 1. Выберите размер

- Размер в map units: `mapX = mapx / 64`, `mapY = mapy / 64` (1 map unit = 512 эльмов).
- `mapx`, `mapy` — число клеток heightmap; делайте их кратными 128 (требование комментария `SMFFormat.h` и целочисленной раскладки `bigTex`/`tileMap`).
- Мир: `Game.mapSizeX = mapx * 8`, `Game.mapSizeZ = mapy * 8` эльмов.
- Мирина: 2×2 map units (`mapx = 128`) — минимум, который согласуется с `bigSquareSize = 128`; для геймплея обычно 8×8 … 32×32 map units (подробнее [performance.md](performance.md)).

### Шаг 2. Подготовьте heightmap

- Массив `uint16[(mapy+1)*(mapx+1)]`, строки по Z, внутри по X.
- Высота: `height = minHeight + raw * (maxHeight - minHeight) / 65536.0`.
- Уровень моря/воды — `0` эльмов. Всё ниже 0 — под водой.
- `mapx × mapy` клеток; вершины на углах, каждая клетка делится диагональю TL→BR.

### Шаг 3. TypeMap и MetalMap

- `typeMap`: `uint8[(mapy/2)*(mapx/2)]`; каждый байт — индекс `terrainTypes` для блока 2×2 клеток. `0` — заранее заданный `Default`.
- `metalMap`: `uint8[(mapy/2)*(mapx/2)]`; значение умножается на `maxMetal` (по умолчанию `0.02`). Пример: пятно значением `255` при `maxMetal = 2.0` даёт `510` металла на квадрат.

### Шаг 4. Текстура поверхности (`.smt` + tile map)

- Каждый тайл: 32×32 пикселя, DXT1, 4 mip-уровня, ровно `680` байт (`512+128+32+8`).
- Tile map: `int32[(mapx/4)*(mapy/4)]` индексов в объединённый список тайлов.
- Один тайл покрывает 4×4 клетки heightmap (32×32 эльма).
- Заголовок `.smt`: `"spring tilefile\0"` (16), `version = 1`, `numTiles`, `tileSize = 32`, `compressionType = 1`.
- В SMF `tilesPtr` указывает на `MapTileHeader {numTileFiles, numTiles}`, затем для каждого файла `int32 count`, имя файла с `\0`, затем массив индексов.
- Альтернатива собственной DXT1-кодировке: переопределить `smf.smtFileName0` и/или использовать готовый `.smt`; но без `.smt` тайлы будут красными.

### Шаг 5. Миникарта

- Либо DXT1 1024×1024 + 8 мипов = `699048` байт по `minimapPtr`, либо
- указать `smf.minimapTex = "maps/minimap.png"` (обычная текстура через `CBitmap`, тогда SMF-секция не читается).

### Шаг 6. Features

- `featurePtr` → `MapFeatureHeader {numFeatureType, numFeatures}` → строки имён → `numFeatures * 24` байт `MapFeatureStruct`.
- Имена должны существовать в `FeatureDefs` игры либо начинаться с `treetype`/`geovent` (движок создаст дефолтный `FeatureDef`).
- `ypos` игнорируется — фича ставится на высоту земли.
- `rotation` — 16-битная угловая единица (как heading), записанная как float; при чтении кастуется к `short`.

### Шаг 7. `mapinfo.lua`

Минимум:

```lua
local mapinfo = {
  name = "My First Map",
  version = "1.0",
  description = "Flat test map",
  author = "me",
  modtype = 3,
  mapfile = "maps/generated.smf",
  maphardness = 100,
  notDeformable = false,
  gravity = 130,
  tidalStrength = 0,
  maxMetal = 0.02,
  extractorRadius = 500,
  teams = {
    [0] = { startPos = { x = 512, z = 512 } },
    [1] = { startPos = { x = mapx * 8 - 512, z = mapy * 8 - 512 } },
  },
  terrainTypes = {
    [0] = { name = "Default", hardness = 1.0, receiveTracks = true,
            moveSpeeds = { tank = 1.0, kbot = 1.0, hover = 1.0, ship = 1.0 } },
  },
}
return mapinfo
```

Полный список полей — [mapinfo.md](mapinfo.md), готовый пример — [examples/mapinfo.lua](examples/mapinfo.lua). Старт-позиции задаются в мировых эльмах (не в клетках); движок читает только `x` и `z` (в примере выше `mapx`/`mapy` — переменные вашего генератора; в готовом файле подставьте числа).

### Шаг 8. Упаковка и проверка

- Упакуйте файлы в zip с расширением `.sd7` (или 7z `.sd7`) либо положите каталог `.sdd` в `maps/`.
- Для проверки удобно использовать `unitsync` (чтение заголовка и info-map'ов) и запустить карту с простым модом. Ошибки заголовка/тайлов видны в `infolog.txt` (сообщения `SMFMapFile`, `CSMFGroundTextures`).
- Убедитесь, что `maps/generated.smt` лежит рядом с `.smf` (имя в списке SMF относительно каталога SMF) или задайте `smf.smtFileName0`.
- В игре проверьте: `Game.mapX/mapY`, `Game.mapSizeX/Z`, `Spring.GetGroundHeight` (ожидается `MAPH`, например 100), `Spring.GetMapStartPositions()` (должны вернуться обе команды).

## Инструменты

| Инструмент | Наличие в репозитории | Статус |
|---|---|---|
| `CBlankMapGenerator` | `rts/Map/Generation/BlankMapGenerator.cpp`; запускается при `[GAME] InitBlank=1` (или `MapSeed != 0`) и генерирует плоскую карту в виртуальный архив | `VERIFIED_SOURCE` |
| `tools/unitsync` | Библиотека для лобби: читает карты, миникарты и info-map'ы, но не создаёт карты | `VERIFIED_SOURCE` |
| `tools/pr-downloader`, `tools/DemoTool`, `tools/benchmark`, `tools/scripts` | Утилиты загрузки/демо/бенчмарков; компилятора карт среди них нет | `VERIFIED_SOURCE` (листинг `tools/`) |
| Внешние редакторы/компиляторы карт | В репозитории отсутствуют; совместимость конкретных сторонних инструментов с этим тегом не проверялась | `UNSUPPORTED`/не проверено |

Вывод: для детерминированной сборки карты проще всего сгенерировать `.smf`, `.smt` и `mapinfo.lua` скриптом (Python/Bash/...) или написать собственный конвертер. Ниже описан минимальный контракт.

### Встроенная пустая карта (`InitBlank`)

`CBlankMapGenerator` (только для сервера, не unitsync) создаёт виртуальный архив с:

- `maps/generated.smf`: плоский heightmap, `typeMap = 0`, `metalMap = 0`, одна тайловая текстура без миникарты (`minimapPtr = 0`), пустые фичи, vegetation extra header;
- `mapinfo.lua` из `mapgenerator/mapinfo_template.lua` с подстановкой имени, описания, старт-позиций `(20,20)` и `(500,500)` и опций MapOptions;
- `maps/generated.smt`: один DXT1-тайл, залитый `blank_map_color_r/g/b`.

MapOptions: `blank_map_x`, `blank_map_y` (значение = размер карты в map units × 2, т.е. `mapx = blank_map_x * 64`; в коде `blankMapX = value / 2`, затем `mapx = mapSize.x * 128`), `blank_map_height` (по умолчанию `50`), `blank_map_color_r/g/b`, `blank_map_splattexscaleN`, `blank_map_splattexmultN`, `blank_map_splatdetailtex`, `blank_map_splatdistr`, `blank_map_splatdetailnormaltex1..4`, `blank_map_splatdetailnormaldiffusealpha`, `blank_map_maxmetal`, `blank_map_extractorradius`. Это удобно для тестов, но для реальной карты нужно писать SMF-секции самостоятельно (в частности, нормальную миникарту и текстуры).

## 4. Минимальный пример генератора на Python

Пример создаёт плоскую карту 4×4 map units (`mapx = mapy = 256`, мир 2048×2048 эльмов) с однотонными DXT1-тайлом и миникартой. Требуется только стандартная библиотека Python. Кодирование сплошного DXT1-блока корректно: `color0 == color1`, все индексы 0.

```python
import struct, zlib, zipfile

MAPX = MAPY = 256          # кратно 128; 256 = 4x4 map units
MAPH = 100.0               # высота в эльмах
COLOR = (40, 120, 60)      # RGB поверхности

def rgb565(r, g, b):
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)

def dxt1_solid_color_mips(r, g, b, size):
    """Возвращает DXT1-данные для size x size (степень двойки >=4) со всеми mip-уровнями."""
    out = bytearray()
    side = size
    c = struct.pack('<HH', rgb565(r, g, b), rgb565(r, g, b))
    while side >= 4:
        blocks = (side // 4) * (side // 4)
        out += (c + b'\0' * 4) * blocks
        side >>= 1
    return bytes(out)

# SMFHeader: magic[16] + 7 int + 2 float + 7 int = 80 байт
SMF_HEADER = struct.Struct('<16s7i2f7i')
assert SMF_HEADER.size == 80

mapx, mapy = MAPX, MAPY
heightmap = struct.pack('<H', 0) * ((mapx + 1) * (mapy + 1))
typemap = bytes((mapx // 2) * (mapy // 2))          # все клетки -> TerrainType 0
metalmap = bytes((mapx // 2) * (mapy // 2))         # можно закрасить пятна
minimap = dxt1_solid_color_mips(*COLOR, 1024)       # 699048 байт
assert len(minimap) == 699048

tile = dxt1_solid_color_mips(*COLOR, 32)            # 680 байт
assert len(tile) == 680
tile_count = (mapx // 4) * (mapy // 4)
tile_map = struct.pack('<I', 0) * tile_count
smt_name = b'generated.smt\0'
tiles_section = (struct.pack('<ii', 1, 1) + struct.pack('<i', 1) + smt_name + tile_map)
feature_section = struct.pack('<ii', 0, 0)          # numFeatureType, numFeatures

body = bytearray()
def add(data):
    off = SMF_HEADER.size + len(body)
    body.extend(data)
    return off

# порядок секций произволен; offsets указывают абсолютные позиции от начала файла
heightmap_ptr = add(heightmap)
typemap_ptr = add(typemap)
tiles_ptr = add(tiles_section)
minimap_ptr = add(minimap)
metalmap_ptr = add(metalmap)
feature_ptr = add(feature_section)

header = SMF_HEADER.pack(
    b'spring map file\0', 1, 0, mapx, mapy, 8, 8, 32,
    MAPH, MAPH,
    heightmap_ptr, typemap_ptr, tiles_ptr, minimap_ptr, metalmap_ptr, feature_ptr,
    0,  # numExtraHeaders
)
smf = header + body

smt_header = struct.pack('<16s4i', b'spring tilefile\0', 1, 1, 32, 1)
smt = smt_header + tile

mapinfo = f'''local mapinfo = {{
  name = "Flat Test Map",
  version = "1.0",
  description = "Generated flat map",
  author = "example",
  modtype = 3,
  mapfile = "maps/generated.smf",
  maphardness = 100,
  notDeformable = false,
  gravity = 130,
  tidalStrength = 0,
  maxMetal = 0.02,
  extractorRadius = 500,
  teams = {{
    [0] = {{ startPos = {{ x = 512, z = 512 }} }},
    [1] = {{ startPos = {{ x = {mapx * 8 - 512}, z = {mapy * 8 - 512} }} }},
  }},
  terrainTypes = {{
    [0] = {{ name = "Default", hardness = 1.0, receiveTracks = true,
            moveSpeeds = {{ tank = 1.0, kbot = 1.0, hover = 1.0, ship = 1.0 }} }},
  }},
}}
return mapinfo
'''

with zipfile.ZipFile('FlatTest.sd7', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('mapinfo.lua', mapinfo)
    z.writestr('maps/generated.smf', smf)
    z.writestr('maps/generated.smt', smt)
print('ok', len(smf), len(smt))
```

### Замечания к примеру

- В heightmap все `uint16 = 0`, `minHeight = maxHeight = MAPH`, поэтому любая точка имеет высоту `MAPH` (формула `base + raw*mod`, `mod = 0`).
- Миникарта и тайл — сплошной цвет; для настоящей карты нужен DXT1-энкодер (в движке используется библиотека `squish`, но готовой CLI-утилиты нет).
- Пример не проверялся запуском в игровом клиенте; он составлен строго по структурам `SMFFormat.h`/`SMFMapFile.cpp`/`SMFGroundTextures.cpp` (`PARTIAL`).
- После генерации запустите проверку из [smf-format.md](smf-format.md#практическая-проверка) и в игре проверьте `Game.mapX == 4`, `Game.mapSizeX == 2048`, `Spring.GetGroundHeight(1024,1024) ≈ 100`, `Spring.GetMapStartPositions()`.

## Типичные ошибки и подводные камни

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Карта не находится в лобби/unitsync | `mapinfo.lua` не возвращает таблицу, синтаксическая ошибка, нет `name` или неверный `mapfile` | Проверьте `infolog.txt`/unitsync; `mapfile` относительный (`maps/generated.smf`) и указывает на существующий файл |
| `mapinfo.lua` для `CMapInfo` падает/ведёт себя иначе | `Spring.GetMapOptions` доступна только в игре, не в unitsync; старт-позиции и `defaultoptions` не должны зависеть от MapOptions | Не используйте `GetMapOptions` в `teams`/загрузке карты (см. [mapinfo.md](mapinfo.md)) |
| `smf.minHeight = 0` всё равно переопределяет высоты | Проверяется `KeyExists("minHeight")`, а не значение | Уберите ключ, если override не нужен |
| Не используйте `minHeight/maxHeight` с одинаковыми значениями для рельефа | Тогда все высоты будут одинаковыми | Задайте разные `minHeight`/`maxHeight` |
| `corrupt header` | Неверная версия/магия/`squareSize`/`tilesize`/`texelPerSquare` | Сверьте `SMFHeader`; `version=1`, `squareSize=8`, `texelPerSquare=8`, `tilesize=32` |
| Все тайлы красные | `.smt` не найден рядом с `.smf` или неверный заголовок/размер тайла | Положите `maps/generated.smt`; 680 байт на тайл; проверьте `smtFileName0` |
| Миникарта мусорная/красная | `minimapPtr = 0`/неверное смещение/секция не 699048 байт | Запишите DXT1-миникарту или задайте `smf.minimapTex` |
| Фичи не появляются/ошибка `unknown map default feature-type` | Имя типа не существует и не `treetype*`/`geovent*`; `ypos` игнорируется | Добавьте `FeatureDef` или используйте допустимое имя; Y считается по земле |
| Карта грузится, но текстуры/`numBigTexX` ломаются | `mapx`/`mapy` не кратны 128 | Делайте размеры кратными 128 (`mapUnitsX * 64`, чётное `mapUnitsX`) |
| Старт-позиции «съехали» | Указаны в клетках, а не в эльмах | Умножьте координаты клеток на 8 |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Архив и загрузка:** `ArchiveScanner` (`ArchiveScanner.cpp#L740-L798`) ищет `mapinfo.lua`/`mapfile`/`.smf`; `MapParser` (`MapParser.cpp#L19-L79`) исполняет `mapinfo.lua` с `Map.fileName`/`Map.fullName`/`Map.configFile` и (в игре) `Spring.GetMapOptions`; `CReadMap::LoadMap` (`ReadMap.cpp#L143-L153`) создаёт `CSMFReadMap`, отклоняя `sm3`; `CSMFMapFile::CheckHeader` (`SMFMapFile.cpp#L16-L28`) проверяет только магию/версию/размеры; `CSMFReadMap` (`SMFReadMap.cpp#L57-L158`) читает heightmap (`min + raw*(max-min)/65536`), typeMap, tiles, minimap, features.

    **Секции:** `MapTileHeader`/`TileFileHeader`/`MapFeatureHeader`/`MapFeatureStruct` (`SMFFormat.h#L125-L184`); `SMFGroundTextures.cpp#L105-L195` (тайлы, fallback `0xaa`, ETC2); `SMFReadMap.cpp#L161-L190` (миникарта/override); `FeatureDefHandler.cpp#L227-L259` и `FeatureHandler.cpp#L64-L103` (`ypos` игнорируется, `rotation` → short).

    **`CBlankMapGenerator`:** создаёт виртуальный архив (`BlankMapGenerator.cpp#L49-L302`), `mapinfo.lua` из `mapgenerator/mapinfo_template.lua`, `minimapPtr = 0`, `vegHeader.size = sizeof(int) = 4`; запускается при `PreGame.cpp#L295-L308`, `GameSetup.cpp#L616-L622`.

    **`InitBlank` MapOptions:** `blank_map_x/y` (`blankMapX = value / 2`, `mapx = mapSize.x * 128`), `blank_map_height` (50), `blank_map_color_r/g/b`, splat-параметры, `blank_map_maxmetal`, `blank_map_extractorradius`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [ArchiveScanner.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L740-L798), [MapParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L79), [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L143-L153).
    - [SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L28-L184), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L16-L348), [SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L57-L357), [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L105-L195).
    - [BlankMapGenerator.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L49-L302), [mapinfo_template.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/mapgenerator/mapinfo_template.lua#L1-L252), [PreGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L295-L308), [GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L616-L647).
    - [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L9-L39), [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L88-L99), [FeatureHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64-L103), [FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L227-L259).

    Статус: формат и загрузка — `VERIFIED_SOURCE`; генератор и примеры — `PARTIAL` (не запускались в игровом клиенте в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`cont/base/maphelper/maphelper/mapinfo.lua#L94-L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/mapinfo.lua#L94-L97)
    - [`cont/base/springcontent/mapgenerator/mapinfo_template.lua#L6-L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/mapgenerator/mapinfo_template.lua#L6-L16)
    - [`rts/Game/GameSetup.cpp#L616-L622`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L616-L622)
    - [`rts/Game/PreGame.cpp#L295-L298`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L295-L298)
    - [`rts/Map/Generation/BlankMapGenerator.cpp#L135-L233`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L135-L233)
    - [`rts/Map/Generation/BlankMapGenerator.cpp#L235-L302`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L235-L302)
    - [`rts/Map/Generation/BlankMapGenerator.cpp#L49-L104`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L49-L104)
    - [`rts/Map/Ground.cpp#L18-L71`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.cpp#L18-L71)
    - [`rts/Map/MapInfo.cpp#L404-L409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L404-L409)
    - [`rts/Map/MapParser.cpp#L47-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L47-L53)
    - [`rts/Map/MapParser.cpp#L62-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L62-L79)
    - [`rts/Map/SMF/SMFFormat.h#L169-L184`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L169-L184)
    - [`rts/Map/SMF/SMFFormat.h#L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L28)
    - [`rts/Map/SMF/SMFFormat.h#L30-L33`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L30-L33)
    - [`rts/Map/SMF/SMFFormat.h#L49-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L49-L50)
    - [`rts/Map/SMF/SMFFormat.h#L64-L65`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L64-L65)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L105-L182`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L105-L182)
    - [`rts/Map/SMF/SMFReadMap.cpp#L146-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L146-L157)
    - [`rts/Map/SMF/SMFReadMap.cpp#L161-L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L161-L170)
    - [`rts/Map/SMF/SMFReadMap.h#L179-L183`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.h#L179-L183)
    - [`rts/Sim/Features/FeatureHandler.cpp#L83-L102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L83-L102)
    - [`tools/unitsync/unitsync.cpp#L870-L1047`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync.cpp#L870-L1047)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт и загрузка.
- [smf-format.md](smf-format.md) — бинарная спецификация SMF/SMT.
- [mapinfo.md](mapinfo.md) — все поля `mapinfo.lua`.
- [heightmap-terrain.md](heightmap-terrain.md) — heightmap и рельеф.
- [texture-maps-water-lighting.md](texture-maps-water-lighting.md) — текстуры и вода.
- [features-start-positions.md](features-start-positions.md) — фичи и старт-позиции.
- [examples/mapinfo.lua](examples/mapinfo.lua) — пример конфигурации.

## Следующий шаг

[Вернуться к разделу «Карты» →](index.md)
