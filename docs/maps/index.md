# Карты Recoil Engine

Возьмите одну уже запускаемую карту и проверьте запуск без изменений. Затем замените только один слой или настройку, например распределение металла. Так проще отличить проблему упаковки карты от проблемы в конкретном файле данных.

В этом разделе объясняется, из чего состоит карта Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), как движок загружает её из архива и как собрать минимальную рабочую карту для теста. Вы познакомитесь с форматами SMF/SMT и `mapinfo.lua`, получите пошаговый пример создания и проверки карты и увидите, куда переходить для углублённого изучения рельефа и производительности.

## Что это такое

**Карта** — это архив (`.sd7`, `.sdz`, `.sdd`, также zip/7z), внутри которого лежат:

- `mapinfo.lua` — метаданные архива (имя, версия, `mapfile`) и конфигурация карты (гравитация, вода, свет, атмосфера, типы местности, старт-позиции);
- `maps/generated.smf` — бинарный файл SMF: heightmap, typeMap, metalMap, tiles, minimap, features;
- `maps/generated.smt` — файл тайловых текстур поверхности;
- опционально `bitmaps/...` или `maps/...` — детализация, splat-текстуры, override-миникарта и т.д.

Движок поддерживает **только один** нативный формат карт — SMF + SMT + `mapinfo.lua`. Legacy-карты `.smd` (TDF) читаются через Lua-конвертер `maphelper`, а формат SM3 удалён.

## Зачем это нужно

Карта задаёт мир игры: где стоят стартовые базы, сколько металла в месторождениях, насколько круты склоны, где вода и какой звук/свет вокруг. В RTS-моде:

- без корректного `mapinfo.lua` движок не узнает имя карты, `mapfile` и старт-позиции;
- без `.smf` не будет рельефа, типов местности и металла;
- без `.smt` поверхность земли будет красной (движок заполнит тайлы `0xaa`).

Типичные практические задачи: сделать тестовую плоскую карту для своего мода, поправить `gravity`/`water.damage`, задать стартовые позиции, подключить свою текстуру или добавить фичи.

## Как это работает

### Что поддерживается

| Формат / сущность | Статус | Комментарий |
|---|---|---|
| SMF (`.smf`) + SMT (`.smt`) + `mapinfo.lua` | `VERIFIED_SOURCE` | Единственный поддерживаемый формат карт: `CReadMap::LoadMap` явно отклоняет `sm3`, а для остальных расширений создаёт `CSMFReadMap` |
| SMD (`.smd`, TDF) legacy | `VERIFIED_SOURCE` | Читается через `maphelper/mapinfo.lua` → `parse_tdf_map.lua`, если в архиве карты нет `mapinfo.lua` |
| Архивы карт (`.sd7`, `.sdz`, `.sdd`, zip/7z) | `VERIFIED_SOURCE` | Карта распаковывается VFS как архив; `ArchiveScanner` ищет `mapinfo.lua`, поле `mapfile` или `.smf` |
| SM3 | `UNSUPPORTED` | Удалён с Spring 95.0 |
| Встроенный редактор/компилятор карт | `UNSUPPORTED` | В `rts/Map/Generation` есть только `CBlankMapGenerator` для генерации пустой карты по `[GAME] InitBlank=1`; редактора и конвертера исходных картинок в репозитории нет |

### Компоненты загрузки

```mermaid
flowchart TD
    A[Старт-скрипт: MapName] --> B[ArchiveScanner: mapinfo.lua + mapfile]
    B --> C[VFS: архив карты]
    C --> D[CGameSetup: старт-позиции через MapParser]
    D --> E[CMapInfo: MapParser + mapinfo/maphelper]
    E --> F[CReadMap::LoadMap → CSMFReadMap]
    F --> G[CSMFMapFile: SMFHeader, heightmap, features]
    G --> H[GetInfoMap: metal/type/grass]
    H --> I[MapDamage / MapInfo / PathManager / FeatureHandler]
```

- **`CReadMap` / `CSMFReadMap`** — базовая абстракция карты и SMF-реализация. `CSMFReadMap` читает заголовок, загружает heightmap, миникарту, текстуры, фичи, строит производные нормали, уклоны и мип-уровни.
- **`CMapInfo`** — разбирает `mapinfo.lua` (или legacy SMD через `maphelper`) и хранит параметры карты: гравитацию, жёсткость, воду, свет, атмосферу, траву, типы местности, константы QTPFS, EFX-настройки.
- **`MapParser`** — обёртка `LuaParser` для конфигурации карты. Ищет `mapinfo.lua` в архиве карты; если его нет, берёт `maphelper/mapinfo.lua` из базового `maphelper.sdz`. Для `.smf` вычисляется `Map.configFile = <имя>.smd`.
- **`maphelper.sdz`** — базовый архив с `maphelper/mapinfo.lua`, `parse_tdf_map.lua`, `applyopts.lua`, `setupopts.lua`, `mapdefaults.lua`, `MapOptions.lua`; автоматически добавляется как зависимость каждой карты.
- **MapOptions** — значения из `[GAME\MapOptions]` старт-скрипта доступны как `Spring.GetMapOptions()` / `Spring.GetMapOption(key)`. Во время парсинга `mapinfo.lua` они доступны только в запущенной игре, но не в unitsync; поэтому старт-позиции не должны зависеть от MapOptions.

Подробнее см. [smf-format.md](smf-format.md), [mapinfo.md](mapinfo.md), [map-creation.md](map-creation.md).

### Базовые единицы и геометрия

| Величина | Значение | Источник |
|---|---|---|
| `SQUARE_SIZE` (эльмов на клетку heightmap) | `8` | `GlobalConstants.h` |
| `SPRING_FOOTPRINT_SCALE` | `2` (клетка блокировки = 2 клетки heightmap = 16 эльмов) | `GlobalConstants.h` |
| `BUILD_SQUARE_SIZE` | `16` эльмов | `GlobalConstants.h` |
| `METAL_MAP_SQUARE_SIZE` | `16` эльмов (half-res карта) | `MetalMap.h` |
| `Game.squareSize` | `8` | `LuaConstGame.cpp` |
| `Game.mapX`, `Game.mapY` | `mapx / 64`, `mapy / 64` (1 «map unit» = 64 клетки = 512 эльмов) | `LuaConstGame.cpp` |
| `Game.mapSizeX` / `Game.mapSizeZ` | `mapx * 8` / `mapy * 8` эльмов | `LuaConstGame.cpp` |
| `Game.gravity` | `-mapInfo->map.gravity * GAME_SPEED^2` (эльмов/с²; внутри хранится в эльмах/кадр²) | `LuaConstGame.cpp`, `MapInfo.cpp` |
| `Game.mapDamage` | `!mapDamage->Disabled()`; `false` при `notDeformable=true` или `ModOptions.DisableMapDamage=1` | `LuaConstGame.cpp`, `MapDamage.cpp` |
| `Game.mapHardness` | `mapInfo->map.hardness` | `LuaConstGame.cpp` |

## Практическая реализация

Соберём минимальную плоскую карту `4×4 map units` (`mapx = mapy = 256`, мир 2048×2048 эльмов) и проверим её в игре. Полный генератор на Python — в [map-creation.md](map-creation.md#4-минимальный-пример-генератора-на-python).

### Шаг 1. Подготовьте структуру архива

```text
FlatTest.sd7 (zip/7z) или FlatTest.sdd/
├── mapinfo.lua
└── maps/
    ├── generated.smf   # heightmap, typeMap, metalMap, tiles, minimap, features
    └── generated.smt   # DXT1-тайлы 32×32, 680 байт на тайл
```

В `mapinfo.lua` обязательно укажите `name`, `mapfile = "maps/generated.smf"` и `modtype = 3` (карта). Минимальный пример:

```lua
local mapinfo = {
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
    teams = {
        [0] = { startPos = { x = 512, z = 512 } },
        [1] = { startPos = { x = 1536, z = 1536 } },
    },
    terrainTypes = {
        [0] = {
            name = "Default", hardness = 1.0, receiveTracks = true,
            moveSpeeds = { tank = 1.0, kbot = 1.0, hover = 1.0, ship = 1.0 },
        },
    },
}
return mapinfo
```

Готовый расширенный пример со всеми полями — [examples/mapinfo.lua](examples/mapinfo.lua); полный список ключей — [mapinfo.md](mapinfo.md).

### Шаг 2. Сгенерируйте SMF и SMT

Используйте готовый Python-генератор из [map-creation.md](map-creation.md#4-минимальный-пример-генератора-на-python): он создаёт `generated.smf` с плоским heightmap, одним DXT1-тайлом, миникартой и `generated.smt`. Сохраните результат в архив `FlatTest.sd7` (zip с расширением `.sd7` или `.sdz`; можно также каталог `.sdd`).

Ключевые требования к формату:

- `mapx` и `mapy` — число клеток heightmap, рекомендуется кратными 128 (для `mapx=256` это 4×4 map units);
- `.smt` содержит тайлы 32×32 DXT1 с 4 мипами ровно по 680 байт;
- `minimapPtr` указывает на DXT1-миникарту 1024×1024 с 8 мипами (699048 байт) либо задайте `mapinfo.smf.minimapTex` с обычной картинкой;
- тайлы лежат рядом с `.smf` в архиве (`maps/generated.smt`), либо имя переопределяется `mapinfo.smf.smtFileName0`.

### Шаг 3. Подключите и запустите

1. Положите `FlatTest.sd7` в каталог `maps/` движка.
2. Запустите игру с минимальным модом (`examples/templates/minimal-game` или ваш мод) и выберите карту в лобби. Если карты нет в списке — проверьте, что `mapinfo.lua` исполняется без ошибок и `name` указан.
3. Запустите локальный матч. В `infolog.txt` не должно быть ошибок `corrupt header`, `SMFMapFile`, `CSMFGroundTextures`.

### Шаг 4. Проверьте карту из Lua

В отладочном виджете или через Lua-консоль выполните:

```lua
local x, z = 1024, 1024
Spring.Echo("map units:", Game.mapX, Game.mapY)
Spring.Echo("map size elmos:", Game.mapSizeX, Game.mapSizeZ)
Spring.Echo("gravity:", Game.gravity, "square:", Game.squareSize)
Spring.Echo("ground height at center:", Spring.GetGroundHeight(x, z))

local starts = Spring.GetMapStartPositions()
for teamID, pos in pairs(starts) do
    Spring.Echo("team", teamID, "start:", pos[1], pos[2], pos[3])
end
```

Ожидаемые значения для нашей карты: `Game.mapX = 4`, `Game.mapY = 4`, `Game.mapSizeX = 2048`, `Game.mapSizeZ = 2048`, `Game.gravity ≈ -130`, `Spring.GetGroundHeight(1024, 1024) ≈ 100`; старт-позиции команд `0` и `1` — `(512, 100, 512)` и `(1536, 100, 1536)`. Если высота равна 0 или карта не находится — сверьтесь с разделами [smf-format.md](smf-format.md) и [map-creation.md](map-creation.md).

## Пример кода

Генератор карты на Python (`PARTIAL`, не запускался в игровом клиенте в рамках документации) — в [map-creation.md](map-creation.md#4-минимальный-пример-генератора-на-python). Ниже — минимальный Lua-скрипт проверки, который можно вставить в unsynced-виджет:

```lua
-- LuaUI/Widgets/map_probe.lua (иллюстрация, PARTIAL)
function widget:Initialize()
    Spring.Echo(("[map_probe] %dx%d map units, %dx%d elmos")
        :format(Game.mapX, Game.mapY, Game.mapSizeX, Game.mapSizeZ))

    local waterLevel = Spring.GetWaterLevel(0, 0)
    Spring.Echo("[map_probe] water level:", waterLevel, "gravity:", Game.gravity)

    local x, z = Game.mapSizeX / 2, Game.mapSizeZ / 2
    Spring.Echo("[map_probe] center height:", Spring.GetGroundHeight(x, z))
end
```

`GetWaterLevel` в этой версии всегда возвращает `0` (вода — плоскость `y=0`). Если `Game.mapX == 0`, карта ещё не загружена или запуск не дошёл до игры.

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `name` | `mapinfo.lua` | string | обязателен для `ArchiveScanner` | Отображаемое имя карты | `name = "Flat Test Map"` |
| `version` | `mapinfo.lua` | string | — | Версия архива | `version = "1.0"` |
| `modtype` | `mapinfo.lua` | int | — | Для карты `3` | `modtype = 3` |
| `mapfile` | `mapinfo.lua` | string | автопоиск `.smf` | Путь к SMF внутри архива | `mapfile = "maps/generated.smf"` |
| `gravity` | `mapinfo.lua` | number | `130.0` | Гравитация карты, эльмы/с² (положительное) | `gravity = 130` |
| `mapHardness` | `mapinfo.lua` | number | `100.0` | Базовая жёсткость грунта (влияет на кратеры) | `mapHardness = 100` |
| `maxMetal` | `mapinfo.lua` | number | `0.02` | Сколько металла даёт значение `255` в metalmap | `maxMetal = 0.02` |
| `extractorRadius` | `mapinfo.lua` | number | `500.0` | Радиус добычи по умолчанию | `extractorRadius = 500` |
| `notDeformable` | `mapinfo.lua` | bool | `false` | Запрещает деформацию рельефа | `notDeformable = false` |
| `teams[i].startPos` | `mapinfo.lua` | table `{x,z}` | — | Старт-позиция команды в мировых эльмах (читаются только `x`,`z`) | `startPos = { x = 512, z = 512 }` |
| `terrainTypes[i].moveSpeeds` | `mapinfo.lua` | table | `1.0` | Множители скорости `tank/kbot/hover/ship` | `moveSpeeds = { tank = 0.5 }` |
| `smf.minHeight/maxHeight` | `mapinfo.lua` | float | из SMF | Переопределение диапазона высот (проверяется наличие ключа) | `smf = { maxHeight = 300 }` |
| `smf.minimapTex` | `mapinfo.lua` | string | — | Обычная картинка миникарты вместо DXT1-секции | `minimapTex = "maps/minimap.png"` |
| `water.damage` | `mapinfo.lua` | number | `0` | Урон в секунду в воде; влияет и на pathfinding | `water = { damage = 5 }` |

Полная таблица полей — в [mapinfo.md](mapinfo.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Карта не появляется в лобби/unitsync | `mapinfo.lua` не исполняется (синтаксическая ошибка), нет `name`, `mapfile` ведёт на несуществующий `.smf` | Запустите `unitsync`/проверьте `infolog.txt`; убедитесь, что `mapinfo.lua` возвращает таблицу и путь относительный (`maps/...`) |
| `corrupt header (v=... ts=... tps=... ss=...)` | Неверная магия/версия/`squareSize`/`tilesize`/`texelPerSquare` в SMF | Сверьте `SMFHeader` с [smf-format.md](smf-format.md); `version=1`, `squareSize=8`, `texelPerSquare=8`, `tilesize=32` |
| Все тайлы земли красные | `.smt` не найден в архиве (движок заполняет тайлы `0xaa`) или неверный размер тайла | Положите `generated.smt` рядом с `.smf` или задайте `smf.smtFileName0`; проверьте 680 байт на тайл |
| Миникарта мусорная/красная | `minimapPtr` не указывает на корректную DXT1-секцию 699048 байт или файл обрезан | Задайте `smf.minimapTex` или пересоберите миникарту с 9 мипами |
| Старт-позиции «съехали» или отсутствуют | Координаты заданы в клетках вместо эльмов, либо зависят от `Spring.GetMapOptions()` (недоступна в unitsync) | Умножьте клетки на 8; не используйте MapOptions для расчёта `teams` |
| Фичи висят на земле, игнорируя `ypos` | `ypos` в SMF не читается — фича ставится на `GetHeightReal(x,z)` | Так и должно быть; для высотных объектов используйте Lua-спавн |
| `notDeformable = true` или `ModOptions.DisableMapDamage=1`, а кратеры не работают | Деформация полностью отключена | Проверьте `Game.mapDamage`; уберите флаг/modoption |
| Карта не кратна 128, текстуры/индексы ломаются | `CheckHeader` не проверяет кратность, но `numBigTexX = mapx/128` и раскладка тайлов требуют кратности | Делайте `mapx`/`mapy` кратными 128 (`mapUnitsX * 64`, где `mapUnitsX` чётное) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`CReadMap` / `CSMFReadMap`:** `CSMFReadMap` открывает `CSMFMapFile`, читает `SMFHeader` (80 байт), высоты (`uint16[(mapx+1)*(mapy+1)]`), `typeMap` и `metalMap` половинного разрешения, секцию тайлов (`MapTileHeader` + список `.smt` + `tileMap`), миникарту (`MINIMAP_SIZE = 699048` байт) и фичи. Производные карты (`centerHeightMap`, `maxHeightMap`, `faceNormals`, `centerNormals`, `slopeMap`, `mipCenterHeightMaps`) строятся в `CReadMap::UpdateHeightMapSynced`.

    **SMF:** сигнатура `"spring map file\0"`, `version=1`; `CheckHeader` проверяет только версию, `tilesize=32`, `texelPerSquare=8`, `squareSize=8` и магию. `mapx`/`mapy` (число клеток) должны быть кратны 128 по комментарию/раскладке текстур, но в `CheckHeader` это не проверяется. `mapInfo.smf.minHeight/maxHeight` переопределяют диапазон высот, если ключ присутствует (`height = minHeight + raw * (maxHeight - minHeight) / 65536.0`).

    **`mapinfo.lua`:** `ArchiveScanner` исполняет файл при сканировании архива и читает `name`, `shortname`, `version`, `description`, `modtype`, `mapfile`, `depend`, `replace`, `onlyLocal`; `CMapInfo` читает гравитацию, жёсткость, воду, свет, атмосферу, траву, `terrainTypes`, `pfs.qtpfsConstants`, `sound` и SMF-override'ы (`smf.*`). `MapParser` перед исполнением добавляет `Map.fileName`, `Map.fullName`, `Map.configFile` и (только в игре, не в unitsync) `Spring.GetMapOptions`. Если `mapinfo.lua` в архиве нет, исполняется `maphelper/mapinfo.lua`, который для `.smd` конвертирует TDF через `parse_tdf_map.lua`.

    **`MapOptions`:** `applyopts.lua` при наличии `mapInfo.defaultoptions` и `Spring.GetMapOptions` переопределяет `voidwater/notdeformable/hardness/gravity/extractorradius/tidalstrength`, ветер и `water.damage` значениями из `[GAME\MapOptions]`. `mapoptions.lua` в архиве карты читается лобби, а не `CMapInfo`.

    **`CBlankMapGenerator`:** запускается при `[GAME] InitBlank=1` (или `MapSeed != 0`) только на сервере, не в unitsync; создаёт виртуальный архив с плоским heightmap, `typeMap=0`, `metalMap=0`, одним DXT1-тайлом и `mapinfo.lua` из `mapgenerator/mapinfo_template.lua`; старт-позиции `(20,20)` и `(500,500)`. Параметры MapOptions: `blank_map_x/y`, `blank_map_height`, `blank_map_color_r/g/b`, `blank_map_maxmetal`, `blank_map_extractorradius`, splat-параметры.

    **Единицы:** `SQUARE_SIZE = 8`, `SPRING_FOOTPRINT_SCALE = 2`, `BUILD_SQUARE_SIZE = 16`, `METAL_MAP_SQUARE_SIZE = 16`, `GAME_SPEED = 30`. `Game.mapX = mapx / 64`, `Game.mapSizeX = mapx * 8`, `Game.gravity = -mapInfo->map.gravity * GAME_SPEED²`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [ReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L143-L153), [ReadMap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.h#L69-L229) — загрузка и интерфейс карты.
    - [ArchiveScanner.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L740-L798) — поиск `mapinfo.lua`/`mapfile`/`.smf`.
    - [MapParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L79) — исполнение `mapinfo.lua`/`maphelper` и старт-позиции.
    - [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L48-L543), [MapInfo.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.h#L28-L263) — поля `mapinfo`.
    - [SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L57-L102), [SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L36-L184), [SMFGroundTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L105-L195) — SMF/SMT.
    - [BlankMapGenerator.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L49-L302), [PreGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L295-L308) — пустая карта и MapOptions.
    - [GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L9-L39), [LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L41-L116) — единицы и константы.
    - [GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L616-L647), [LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1332-L1353) — MapOptions.

    Статус: структура форматов и загрузка — `VERIFIED_SOURCE`; пример карты и генератор — `PARTIAL` (иллюстрация, не проверялись запуском в игровом клиенте в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`cont/base/maphelper/CMakeLists.txt#L4-L13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/CMakeLists.txt#L4-L13)
    - [`cont/base/maphelper/maphelper/parse_tdf_map.lua#L188-L223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/parse_tdf_map.lua#L188-L223)
    - [`rts/Game/GameSetup.cpp#L647`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L647)
    - [`rts/Game/PreGame.cpp#L295-L298`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L295-L298)
    - [`rts/Game/PreGame.cpp#L301-L308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L301-L308)
    - [`rts/Lua/LuaConstGame.cpp#L107-L108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L107-L108)
    - [`rts/Lua/LuaConstGame.cpp#L114-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L114-L116)
    - [`rts/Lua/LuaConstGame.cpp#L47-L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L47-L48)
    - [`rts/Lua/LuaConstGame.cpp#L83-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L83-L85)
    - [`rts/Lua/LuaConstGame.cpp#L88-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L88-L99)
    - [`rts/Lua/LuaConstGame.cpp#L95-L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L95-L98)
    - [`rts/Map/Generation/BlankMapGenerator.cpp#L107-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L107-L124)
    - [`rts/Map/MapDamage.cpp#L18-L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32)
    - [`rts/Map/MapInfo.cpp#L101-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L101-L103)
    - [`rts/Map/MapInfo.cpp#L48-L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L48-L78)
    - [`rts/Map/MapParser.cpp#L19-L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L37)
    - [`rts/Map/MapParser.cpp#L19-L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L59)
    - [`rts/Map/MapParser.cpp#L24-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L24-L35)
    - [`rts/Map/MapParser.cpp#L47-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L47-L53)
    - [`rts/Map/MetalMap.h#L13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.h#L13)
    - [`rts/Map/ReadMap.cpp#L148-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/ReadMap.cpp#L148-L150)
    - [`rts/Sim/Misc/GlobalConstants.h#L19-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L19-L24)
    - [`rts/Sim/Misc/GlobalConstants.h#L26-L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L26-L39)
    - [`rts/Sim/Misc/GlobalConstants.h#L9-L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L9-L17)
    - [`rts/System/FileSystem/ArchiveScanner.cpp#L784-L797`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L784-L797)

## Связанные материалы

- [smf-format.md](smf-format.md) — бинарный формат SMF/SMT, заголовки, смещения, проверки парсера, endianness.
- [mapinfo.md](mapinfo.md) — все поля `mapinfo.lua` (и legacy SMD), значения по умолчанию, `MapOptions`.
- [map-creation.md](map-creation.md) — практическое создание карты, структура архива, пример генератора.
- [heightmap-terrain.md](heightmap-terrain.md) — heightmap, `CGround`, `SmoothHeightMesh`, типы местности, slope/water depth.
- [texture-maps-water-lighting.md](texture-maps-water-lighting.md) — текстуры SMF, minimap/metalmap/typemap/grassmap, вода, свет, атмосфера.
- [terrain-deformation.md](terrain-deformation.md) — взрывы, `CMapDamage`, Lua heightmap API, пределы и пересчёт.
- [features-start-positions.md](features-start-positions.md) — фичи из SMF, старт-позиции, старт-боксы.
- [terrain-boundaries.md](terrain-boundaries.md) — размеры карты, границы, лимиты объектов, требования к кратности.
- [custom-terrain.md](custom-terrain.md) — честный разбор траншей, тоннелей, мостов и многоуровневого рельефа.
- [performance.md](performance.md) — стоимость heightmap, рендера, pathfinding и советы по размерам.
- [examples/mapinfo.lua](examples/mapinfo.lua) — минимальный пример конфигурации карты.
- Связанные разделы вне зоны карт: [terrain/index.md](../terrain/index.md), [pathfinding/movemath.md](../pathfinding/movemath.md), [collision/index.md](../collision/index.md).

## Следующий шаг

[Перейти к разделу «Рельеф (terrain)» →](../terrain/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Pathfinding](../pathfinding/index.md){ .md-button }

[Далее: Рельеф →](../terrain/index.md){ .md-button .md-button--primary .lesson-next }

</div>
