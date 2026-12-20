# Карты: SMF, SMT, SMD и `mapinfo.lua`

Краткий обзор форматов карт Recoil Engine `2026.11.11`: из каких файлов
состоит карта, что читает `MapParser`/`CMapInfo` и чем отличаются
`mapinfo.lua` и legacy `.smd`. Подробная бинарная спецификация SMF/SMT — в
[../maps/smf-format.md](../maps/smf-format.md); поля `mapinfo.lua` — в
[../maps/mapinfo.md](../maps/mapinfo.md).

## Состав карты

| Файл | Назначение | Загрузчик | Статус |
|---|---|---|---|
| `maps/<name>.smf` | Основной файл: заголовок, heightmap, type/metal map, tilesPtr, minimap, features | `CSMFMapFile`/`CSMFReadMap` | `VERIFIED_SOURCE` |
| `maps/<name>.smt` (или имена из `mapinfo.smf.smtFileName*`) | Тайлы 32×32 DXT1 (680 байт/тайл, 4 mip-уровня) | `CSMFGroundTextures` | `VERIFIED_SOURCE` |
| `<name>.smd` | Legacy TDF-описание карты (если нет `mapinfo.lua`); читается через `maphelper/mapinfo.lua` | `MapParser`/`CFileHandler` | `VERIFIED_SOURCE` |
| `mapinfo.lua` | Lua-описание карты (атмосфера, вода, свет, травы, сплаты, старт-позиции, опции) | `MapParser`/`CMapInfo` | `VERIFIED_SOURCE` |
| `MapOptions.lua` (опционально в архиве карты) | Описание map options для лобби (`unitsync`) | `option_parseMapOptions` | `VERIFIED_SOURCE` |

## Формат SMF

Подробности и точные смещения — в
[../maps/smf-format.md](../maps/smf-format.md). Основные факты:

- `SMFHeader` (80 байт, little-endian): `magic "spring map file\0"`,
  `version == 1`, `mapid`, `mapx`, `mapy`, `squareSize == 8`,
  `texelPerSquare == 8`, `tilesize == 32`, `minHeight`, `maxHeight`,
  offsets (`heightmapPtr`, `typeMapPtr`, `tilesPtr`, `minimapPtr`,
  `metalmapPtr`, `featurePtr`), `numExtraHeaders`
  ([`SMFFormat.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L43-L70),
  [`SMFMapFile.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L16-L27)).
- `CheckHeader` проверяет только `version/tilesize/texelPerSquare/squareSize/magic`;
  размеры карты и смещения не валидируются в заголовке.
- По комментарию формата `mapx`/`mapy` должны быть кратны 128 (часть кода
  делит на 128/4/2). Мир: `mapSizeX = mapx * 8` эльмов.
- Миникарта: `MINIMAP_SIZE = 699048` байт (DXT1 1024×1024 + 8 mip-уровней).
- `TileFileHeader` `.smt`: `magic "spring tilefile\0"`, `version == 1`,
  `tileSize == 32`, `compressionType == 1` (DXT1).
- `ExtraHeader` типы: `MEH_None = 0`, `MEH_Vegetation = 1` (ground vegetation
  map `mapx/4 * mapy/4`).

## `MapParser` и выбор `mapinfo.lua`

`MapParser` ищет `mapinfo.lua` в режиме `SPRING_VFS_MAP_BASE` (`"mb"`); если
его нет в архиве карты — использует `maphelper/mapinfo.lua` из basecontent.
В окружение парсера передаётся таблица `Map` с полями `fileName`, `fullName`,
`configFile`, а также `Spring.GetMapOptions` (кроме `UNITSYNC`/`DEDICATED`).
`GetMapConfigName` для `.smf` возвращает `<dir>/<basename>.smd`, иначе сам
`mapFileName`
([`MapParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L66)).
Если `mapinfo.lua` возвращает TDF-текст (например, содержимое `.smd`),
`maphelper/mapinfo.lua` парсит его через `parse_tdf_map.lua`.

`CMapInfo` читает из `mapinfo.lua` глобальные поля (`description`, `author`,
`maphardness`, `notDeformable`, `gravity`, `tidalStrength`, `maxMetal`,
`extractorRadius`, `voidAlphaMin`, `voidWater`, `voidGround`), а также таблицы
`atmosphere`, `splats`, `grass`, `lighting`, `water`, `smf`, `terrainTypes`,
`pfs`, `sound`
([`MapInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L50-L120)).
Значения по умолчанию и примеры — в [../maps/mapinfo.md](../maps/mapinfo.md).

> В 2026.07 в `mapinfo.lua` добавлены/поддерживаются ключи blank map generator
> (`blank_map_splatdetailtex`, `blank_map_splatdistr`, ...); `BlankMapGenerator`
> также понимает `blank_map_x/y/height/color_*` и legacy `new_map_*`
> ([`BlankMapGenerator.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L48-L95)).

## Архивы карт

- Карта — архив `.sd7/.sdz/.sdd` (или `.sva`, генерируемый blank map), внутри
  которого в корне лежат `mapinfo.lua` и/или `.smf`. Сканер определяет карту по
  `mapinfo.lua` или найденному `.smf`; для карт автоматически добавляется
  зависимость `Map Helper v1` (`maphelper.sdz`).
- Если в `mapinfo.lua` не указан `mapfile`, сканер ищет `.smf` по архиву и
  советует указать `mapfile` для ускорения загрузки
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L749-L767)).
- Приоритет поиска VFS для карты: `mb` (архив карты, затем base) и `Mmeb` для
  общих запросов, если игра не переопределяет файл — см. [vfs.md](vfs.md).

## Практическая реализация: пример чтения заголовка SMF (Python)

```python
import struct, sys

# SMFHeader: см. rts/Map/SMF/SMFFormat.h; little-endian, 80 байт
FMT = "<16s7i2f7i"
names = ["magic","version","mapid","mapx","mapy","squareSize","texelPerSquare",
         "tilesize","minHeight","maxHeight","heightmapPtr","typeMapPtr",
         "tilesPtr","minimapPtr","metalmapPtr","featurePtr","numExtraHeaders"]
with open(sys.argv[1], "rb") as f:
    data = f.read(80)
vals = dict(zip(names, struct.unpack(FMT, data)))
print(vals["magic"].split(b"\0")[0].decode("ascii", "replace"),
      "v", vals["version"], "map", vals["mapx"], "x", vals["mapy"],
      "world", vals["mapx"]*8, "x", vals["mapy"]*8, "elmos")
```

Проверка на реальной карте не выполнялась (`PARTIAL`); точные смещения и
структуры — в [../maps/smf-format.md](../maps/smf-format.md).

## Ограничения

- Максимальный размер карты жёстко не проверяется в `CheckHeader`, но HAPFS
  требует `mapx/mapy <= 0xFFFF` (assert), QTPFS хранит координаты в
  `unsigned short`; память растёт квадратично
  ([`HAPFS/PathManager.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/HAPFS/PathManager.cpp#L82-L85),
  [`QTPFS/Node.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Path/QTPFS/Node.h#L182-L190)).
- Минимальные/максимальные значения высот, воды и т.д. могут переопределяться
  `mapinfo.lua` и `modrules` (`system.forcedMapGravityStrength`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Карта не найдена сканером | Архив с расширением не `.sd7/.sdz/.sdd`, либо в корне нет `mapinfo.lua`/`.smf` | Проверьте расширение и корень архива ([archives.md](archives.md)) |
| `corrupt header for ...` в логе | Неверный `magic`/`version`/`squareSize`/`texelPerSquare`/`tilesize` в `.smf` | Сверьте заголовок по `SMFFormat.h` и примеру выше |
| Предупреждение `set the 'mapfile' key in mapinfo.lua ... for faster loading!` | В `mapinfo.lua` не указан `mapfile` | Добавьте `mapfile = "maps/..."` в `mapinfo.lua` |
| `mapinfo.lua` не читается, но карта загружается как карта | Ошибка в `mapinfo.lua`/`.smd`; при этом сканер всё равно видит `mapinfo.lua` | Проверьте синтаксис и `LogSections`; `MapParser`/`CMapInfo` выдадут ошибку при парсинге ([../maps/mapinfo.md](../maps/mapinfo.md)) |
| `.smt` не загружаются | Неверный `TileFileHeader` (`tileSize != 32`, `compressionType != 1`) или путь в `smfFileName` | Проверьте заголовок `.smt` и ссылки из `mapinfo.lua` |
| Слишком большая карта вызывает assert/нестабильность | `mapx`/`mapy` больше `0xFFFF` или не кратны 128 | Уменьшите размер/выровняйте размеры карты |

## Технические подробности

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/Map/SMF/SMFFormat.h`,
    `SMFMapFile.cpp`, `SMFReadMap.cpp`, `SMFGroundTextures.cpp`,
    `rts/Map/MapParser.cpp`, `MapInfo.cpp`,
    `rts/System/FileSystem/ArchiveScanner.cpp`,
    `rts/Map/Generation/BlankMapGenerator.cpp`,
    `rts/Sim/Path/HAPFS/PathManager.cpp`, `rts/Sim/Path/QTPFS/Node.h`.
    Статусы: `VERIFIED_SOURCE`; пример Python помечен `PARTIAL`.

## Связанные материалы

- [../maps/smf-format.md](../maps/smf-format.md),
  [../maps/mapinfo.md](../maps/mapinfo.md),
  [../maps/map-creation.md](../maps/map-creation.md)
- [archives.md](archives.md), [vfs.md](vfs.md)
- [../tools/model-and-map-editors.md](../tools/model-and-map-editors.md)
