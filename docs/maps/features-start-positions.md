# Фичи карты, старт-позиции и старт-боксы

Источники: `rts/Map/SMF/SMFMapFile.cpp`, `Sim/Features/FeatureHandler.cpp`, `FeatureDefHandler.cpp`, `Map/MapParser.cpp`, `Game/GameSetup.cpp`, `Sim/Misc/Team.cpp`, `Sim/Misc/AllyTeam.*`, `LuaSyncedRead.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Фичи из SMF

### Загрузка

1. `CSMFReadMap` при создании вызывает `mapFile.ReadFeatureInfo()` — читает `MapFeatureHeader` и строки имён типов, запоминает `featureFileOffset` ([SMFReadMap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L81-L102), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L138-L165)).
2. `CGame::LoadSimulation` вызывает `featureDefHandler->LoadFeatureDefsFromMap()`, затем (если не загружается сохранение) `featureHandler.LoadFeaturesFromMap()` ([Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L725-L733)).
3. `LoadFeatureDefsFromMap` для каждого имени типа из SMF:
   - если `FeatureDef` игры с таким именем уже существует — используется он;
   - если имя содержит `treetype` — создаётся дефолтный `FeatureDef` дерева (`drawType = DRAWTYPE_TREE + суффикс`, здоровье 5, масса 20, footprint 2×2, `collisionVolume` сфера по умолчанию);
   - если имя содержит `geovent` — создаётся дефолтный геовент (`geoThermal = true`, несоприкасаемый, `collisionVolume` игнорируется);
   - иначе — ошибка в лог `unknown map default feature-type` ([FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L160-L205), [FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L227-L259)).
   - Если карта не объявляет `geovent`, дефолтный `geovent` всё равно добавляется ([FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L254-L259)).
4. `LoadFeaturesFromMap` для каждой записи `MapFeatureStruct` создаёт фичу с позицией `(x, GetHeightReal(x,z), z)`, поворотом `static_cast<short>(rotation)`, `FACING_SOUTH`; `ypos` и `relativeSize` из SMF игнорируются ([FeatureHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64-L103)).

### Формат записи в SMF

- `MapFeatureHeader { int32 numFeatureType; int32 numFeatures; }`.
- Строки типов: `numFeatureType` zero-terminated строк, каждая максимум 31 символ (буфер 32, `char[16384][32]`; при большем числе типов — исключение) ([SMFMapFile.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.h#L62), [SMFMapFile.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L144-L164)).
- Записи `MapFeatureStruct` (24 байта): `int32 featureType` (индекс строки типа), `float xpos`, `float ypos`, `float zpos`, `float rotation`, `float relativeSize` ([SMFFormat.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L140-L167)).

### Ограничения и особенности

- `blockHeightChanges` у здания (`levelGround=true`) защищает клетки под ним от деформации кратерами/выравниванием; фичи с `collidable=false` не блокируют движение (см. `SetFeatureBlocking`/`collisionVolume`).
- У фич есть `collisionVolume`/`selectionVolume` из `FeatureDef` (или Lua `Spring.SetFeatureCollisionVolumeData`); при отсутствии кастомного объёма используется сфера по модели или footprint ([FeatureDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L129-L142), [Feature.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L241-L245)).
- `Spring.GetMapStartPositions` и карта не обязаны создавать фичи; для терраин-объектов вроде камней/деревьев используйте FeatureDefs игры + SMF feature list, либо Lua-спавн.
- Максимум фич — `MAX_FEATURES = 32000` ([GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114-L116)).

## Старт-позиции (`teams`)

### Источник и парсинг

Старт-позиции карты лежат в `mapinfo.lua` (или legacy `.smd`, конвертируется `parse_tdf_map` из `[TeamN] startposx/startposz`) в таблице `teams`:

```lua
teams = {
  [0] = { startPos = { x = 1024, z = 1024 } },
  [1] = { startPos = { x = 3072, z = 3072 } },
}
```

`MapParser::GetStartPos(team, pos)` читает только `teams[team].startPos.x` и `.z`; `y` не задаётся ([MapParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L62-L79)). Статус `VERIFIED_SOURCE`.

### Как используются старт-позиции

- При `StartPosType` `Fixed` (0) или `Random` (1) `CGameSetup::LoadStartPositions` загружает позиции из карты: для каждой команды берёт `teamStartNum` (при Random — случайная перестановка, засиженная от `setupText`), вызывает `MapParser::GetStartPos`; при отсутствии — предупреждение и команда остаётся без позиции ([GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L262-L301)).
- `StartPosType` 2/3 (выбор в игре/до игры) старт-позиции из карты не загружаются этим путём (`if (startPosType != Fixed && != Random) return`) ([GameSetup.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L282-L283)).
- `CTeam::ClampStartPosInStartBox` ограничивает позицию старт-боксом альянса (доли карты `0..1`) ([Team.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L105-L115)).
- `Spring.GetMapStartPositions()` заново парсит карту и возвращает таблицу `[teamID] = {x,y,z}`, обрывая обход на первом отсутствующем `startPos` (из-за `return false` в колбэке) ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1612-L1635)). `VERIFIED_SOURCE`; поведение обрыва — `PARTIAL` (потенциально неожиданное).
- `Spring.GetTeamStartPosition(teamID)` возвращает актуальную позицию команды и валидность ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1594-L1610)).

### Зависимость от MapOptions

Старт-позиции загружаются до инициализации `CMapInfo`/опций карты: в `PreGame::StartServer` они читаются сразу после добавления архива карты в VFS, и комментарий явно говорит, что старт-позиции **не могут зависеть от MapOptions** ([PreGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L300-L308)). При правке `mapinfo.lua` не используйте `Spring.GetMapOptions()` для вычисления `teams` (в unitsync функции нет, а при серверном старте опции ещё не доступны). Статус `VERIFIED_SOURCE`.

## Старт-боксы (`startRect*`)

- Старт-бокс — прямоугольник в **долях карты** (`0..1`): `AllyTeam.startRectLeft/Top/Right/Bottom`, по умолчанию весь мир `(0,0)-(1,1)` ([AllyTeam.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/AllyTeam.h#L24-L28)).
- Задаются старт-скриптом через `[ALLYTEAMn] StartRectLeft/Top/Right/Bottom` (значения парсятся как float) либо `Spring.SetAllyTeamStartBox` (кламп `[0,1]`) ([AllyTeam.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/AllyTeam.cpp#L18-L40), [TeamHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L110-L125)).
- Lua: `Spring.GetAllyTeamStartBox(allyTeamID)` возвращает мировые эльмы `xmin,zmin,xmax,zmax` через умножение на `mapDims.mapx*8`/`mapDims.mapy*8` ([LuaSyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1563-L1581)); `CTeam::ClampStartPosInStartBox` использует те же доли ([Team.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L89-L115)).
- В `mapinfo.lua` старт-боксов нет: это параметр игры/лобби/старт-скрипта, а не карты.

## `Game.mapX/mapY/mapSizeX/mapSizeZ`

Эти константы доступны Lua после загрузки карты (`readMap != nullptr`): `Game.mapX = mapx / 64`, `Game.mapY = mapy / 64`, `Game.mapSizeX = mapx * 8`, `Game.mapSizeZ = mapy * 8` ([LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L88-L99)). Внимание: `Game.mapX` округляет вниз (`/64`), поэтому для корректного значения `mapx` должен быть кратен 64 (рекомендуется 128). Также доступны `Game.squareSize = 8`, `Game.metalMapSquareSize = 16`, `Game.footprintScale = 2`, `Game.buildSquareSize = 16`, `Game.buildGridResolution = 2` ([LuaConstGame.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L41-L57)).
