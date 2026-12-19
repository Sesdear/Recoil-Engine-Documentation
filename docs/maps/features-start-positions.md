# Фичи карты, старт-позиции и старт-боксы

Страница описывает, как в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) загружаются фичи из SMF, задаются старт-позиции команд и старт-боксы альянсов. Сначала — практические примеры и проверка, затем — формат SMF и правила загрузки, затем — технические подробности.

## Что это такое

- **Фичи из SMF** — список типов и экземпляров фич внутри `.smf` (`MapFeatureHeader`, имена типов, `MapFeatureStruct`). При загрузке движок берёт `FeatureDef` из игры или создаёт дефолтный (`treetype*`/`geovent*`).
- **Старт-позиции (`teams`)** — таблица в `mapinfo.lua`: `teams[teamID].startPos = {x = ..., z = ...}` в мировых эльмах.
- **Старт-боксы** — прямоугольники в долях карты (`0..1`), задающие зону выбора старта для альянса; задаются старт-скриптом, а не `mapinfo.lua`.

## Зачем это нужно

- Камень, дерево или геовент на карте — это фича; без корректных имён/`FeatureDef` они не появятся или дадут ошибку в логе.
- Старт-позиции определяют, где появляются команды в режимах `Fixed`/`Random`.
- Старт-боксы ограничивают случайный выбор старта и используются ИИ/лобби.

## Практическая реализация

### Фичи из SMF: что проверить

1. В SMF имена типов фич должны либо существовать в `FeatureDefs` игры, либо начинаться с `treetype`/`geovent` (движок создаст дефолтный `FeatureDef`). Иначе в логе будет `unknown map default feature-type`.
2. Позиция по Y не задаётся: `ypos` из SMF игнорируется, фича ставится на `CGround::GetHeightReal(x,z)`.
3. Проверка в игре: после запуска карты выполните

```lua
local feats = Spring.GetFeaturesInRectangle(0, 0, Game.mapSizeX, Game.mapSizeZ)
Spring.Echo("features:", #feats)
for i = 1, math.min(3, #feats) do
    local fid = feats[i]
    local defID = Spring.GetFeatureDefID(fid)
    local x, y, z = Spring.GetFeaturePosition(fid)
    Spring.Echo(("feature %d def=%d pos=(%.1f, %.1f, %.1f)"):format(fid, defID or -1, x, y, z))
end
```

Ожидается: число фич совпадает со списком в SMF, координаты `y` лежат на земле.

### Старт-позиции

```lua
-- mapinfo.lua
teams = {
    [0] = { startPos = { x = 1024, z = 1024 } },
    [1] = { startPos = { x = 3072, z = 3072 } },
}
```

Координаты — мировые эльмы, читаются только `startPos.x` и `startPos.z` (`y` не задаётся).

Проверка в игре:

```lua
local starts = Spring.GetMapStartPositions()
for teamID, pos in pairs(starts) do
    Spring.Echo("team", teamID, "start:", pos[1], pos[2], pos[3])
end

local teamID = Spring.GetMyTeamID()
local x, y, z = Spring.GetTeamStartPosition(teamID)
Spring.Echo("my team start:", x, y, z)
```

> `Spring.GetMapStartPositions()` обрывает обход на первом отсутствующем `startPos` (из-за `return false` в колбэке), поэтому задавайте `teams` непрерывно с `0` (или не полагайтесь на «дырки» в индексах) — `PARTIAL`.

### Старт-боксы

Старт-бокс задаётся в старт-скрипте:

```ini
[ALLYTEAM0]
StartRectLeft=0.0
StartRectTop=0.0
StartRectRight=0.5
StartRectBottom=1.0
```

Или из Lua: `Spring.SetAllyTeamStartBox(allyTeamID, xmin, zmin, xmax, zmax)` (доли `[0,1]`). Проверка: `Spring.GetAllyTeamStartBox(allyTeamID)` возвращает мировые эльмы `xmin, zmin, xmax, zmax`.

## Фичи из SMF

### Загрузка

1. `CSMFReadMap` при создании вызывает `mapFile.ReadFeatureInfo()` — читает `MapFeatureHeader` и строки имён типов, запоминает `featureFileOffset`.
2. `CGame::LoadSimulation` вызывает `featureDefHandler->LoadFeatureDefsFromMap()`, затем (если не загружается сохранение) `featureHandler.LoadFeaturesFromMap()`.
3. `LoadFeatureDefsFromMap` для каждого имени типа из SMF:
   - если `FeatureDef` игры с таким именем уже существует — используется он;
   - если имя содержит `treetype` — создаётся дефолтный `FeatureDef` дерева (`drawType = DRAWTYPE_TREE + суффикс`, здоровье 5, масса 20, footprint 2×2, `collisionVolume` сфера по умолчанию);
   - если имя содержит `geovent` — создаётся дефолтный геовент (`geoThermal = true`, несоприкасаемый, `collisionVolume` игнорируется);
   - иначе — ошибка в лог `unknown map default feature-type`.
   - Если карта не объявляет `geovent`, дефолтный `geovent` всё равно добавляется.
4. `LoadFeaturesFromMap` для каждой записи `MapFeatureStruct` создаёт фичу с позицией `(x, GetHeightReal(x,z), z)`, поворотом `static_cast<short>(rotation)`, `FACING_SOUTH`; `ypos` и `relativeSize` из SMF игнорируются.

### Формат записи в SMF

- `MapFeatureHeader { int32 numFeatureType; int32 numFeatures; }`.
- Строки типов: `numFeatureType` zero-terminated строк, каждая максимум 31 символ (буфер 32, `char[16384][32]`; при большем числе типов — исключение).
- Записи `MapFeatureStruct` (24 байта): `int32 featureType` (индекс строки типа), `float xpos`, `float ypos`, `float zpos`, `float rotation`, `float relativeSize`.

### Ограничения и особенности

- `blockHeightChanges` у здания (`levelGround = true`) защищает клетки под ним от деформации кратерами/выравниванием; фичи с `collidable = false` не блокируют движение (см. `SetFeatureBlocking`/`collisionVolume`).
- У фич есть `collisionVolume`/`selectionVolume` из `FeatureDef` (или Lua `Spring.SetFeatureCollisionVolumeData`); при отсутствии кастомного объёма используется сфера по модели или footprint.
- `Spring.GetMapStartPositions` и карта не обязаны создавать фичи; для терраин-объектов вроде камней/деревьев используйте `FeatureDefs` игры + SMF feature list либо Lua-спавн.
- Максимум фич — `MAX_FEATURES = 32000`.

## Старт-позиции (`teams`)

### Источник и парсинг

Старт-позиции карты лежат в `mapinfo.lua` (или legacy `.smd`, конвертируется `parse_tdf_map` из `[TeamN] startposx/startposz`) в таблице `teams`:

```lua
teams = {
    [0] = { startPos = { x = 1024, z = 1024 } },
    [1] = { startPos = { x = 3072, z = 3072 } },
}
```

`MapParser::GetStartPos(team, pos)` читает только `teams[team].startPos.x` и `.z`; `y` не задаётся. Статус `VERIFIED_SOURCE`.

### Как используются старт-позиции

- При `StartPosType` `Fixed` (0) или `Random` (1) `CGameSetup::LoadStartPositions` загружает позиции из карты: для каждой команды берёт `teamStartNum` (при `Random` — случайная перестановка, засиженная от `setupText`), вызывает `MapParser::GetStartPos`; при отсутствии — предупреждение и команда остаётся без позиции.
- `StartPosType` 2/3 (выбор в игре/до игры) старт-позиции из карты не загружаются этим путём (`if (startPosType != Fixed && != Random) return`).
- `CTeam::ClampStartPosInStartBox` ограничивает позицию старт-боксом альянса (доли карты `0..1`).
- `Spring.GetMapStartPositions()` заново парсит карту и возвращает таблицу `[teamID] = {x,y,z}`, обрывая обход на первом отсутствующем `startPos` (из-за `return false` в колбэке). `VERIFIED_SOURCE`; поведение обрыва — `PARTIAL` (потенциально неожиданное).
- `Spring.GetTeamStartPosition(teamID)` возвращает актуальную позицию команды и валидность.

### Зависимость от MapOptions

Старт-позиции загружаются до инициализации `CMapInfo`/опций карты: в `PreGame::StartServer` они читаются сразу после добавления архива карты в VFS, и комментарий явно говорит, что старт-позиции **не могут зависеть от MapOptions**. При правке `mapinfo.lua` не используйте `Spring.GetMapOptions()` для вычисления `teams` (в unitsync функции нет, а при серверном старте опции ещё не доступны). Статус `VERIFIED_SOURCE`.

## Старт-боксы (`startRect*`)

- Старт-бокс — прямоугольник в **долях карты** (`0..1`): `AllyTeam.startRectLeft/Top/Right/Bottom`, по умолчанию весь мир `(0,0)-(1,1)`.
- Задаются старт-скриптом через `[ALLYTEAMn] StartRectLeft/Top/Right/Bottom` (значения парсятся как float) либо `Spring.SetAllyTeamStartBox` (кламп `[0,1]`).
- Lua: `Spring.GetAllyTeamStartBox(allyTeamID)` возвращает мировые эльмы `xmin,zmin,xmax,zmax` через умножение на `mapDims.mapx*8`/`mapDims.mapy*8`; `CTeam::ClampStartPosInStartBox` использует те же доли.
- В `mapinfo.lua` старт-боксов нет: это параметр игры/лобби/старт-скрипта, а не карты.

## `Game.mapX/mapY/mapSizeX/mapSizeZ`

Эти константы доступны Lua после загрузки карты (`readMap != nullptr`): `Game.mapX = mapx / 64`, `Game.mapY = mapy / 64`, `Game.mapSizeX = mapx * 8`, `Game.mapSizeZ = mapy * 8`. Внимание: `Game.mapX` округляет вниз (`/64`), поэтому для корректного значения `mapx` должен быть кратен 64 (рекомендуется 128). Также доступны `Game.squareSize = 8`, `Game.metalMapSquareSize = 16`, `Game.footprintScale = 2`, `Game.buildSquareSize = 16`, `Game.buildGridResolution = 2`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Фичи отсутствуют, в логе `unknown map default feature-type` | Имя типа в SMF не существует в `FeatureDefs` и не содержит `treetype`/`geovent` | Добавьте `FeatureDef` или переименуйте тип в SMF; проверьте `infolog.txt` |
| Фича висит в воздухе/под землёй | Пытались задать `y` в SMF `ypos` | `ypos` игнорируется; фича ставится на `GetHeightReal(x,z)`. Для высотных объектов используйте Lua-спавн |
| `excess feature-types defined` | `numFeatureType > 16384` (буфер `char[16384][32]`) | Сократите число уникальных типов фич |
| Имя типа фичи обрезано/не читается | Строка длиннее 31 символа или без `\0` | Ограничьте имя 31 символом + нулевой терминатор |
| `Spring.GetMapStartPositions()` не содержит команды после первой пустой | Обход обрывается на первом отсутствующем `startPos` | Заполняйте `teams` непрерывно начиная с `0`; проверяйте `Spring.GetTeamStartPosition` |
| Старт-позиции «съехали» | Координаты заданы в клетках, а не эльмах, или зависят от MapOptions | Умножьте клетки на 8; не используйте `Spring.GetMapOptions()` в расчёте `teams` |
| Старт-позиции не применяются при выборе в лобби | `StartPosType` 2/3 не загружают `teams` из карты | Используйте `Fixed`/`Random` или задавайте позиции лобби |
| `SetAllyTeamStartBox` не ограничивает позицию | Значения вне `[0,1]` клампятся; бокс применяется через `ClampStartPosInStartBox` | Проверьте `GetAllyTeamStartBox`; помните, что старт-боксы — не часть `mapinfo.lua` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Фичи:** `SMFMapFile::ReadFeatureInfo` (`SMFMapFile.cpp#L138-L165`), `SMFReadMap` (`SMFReadMap.cpp#L81-L102`), `LoadFeatureDefsFromMap` (`FeatureDefHandler.cpp#L160-L259`), `LoadFeaturesFromMap` (`FeatureHandler.cpp#L64-L103`), `MapFeatureStruct`/`MapFeatureHeader` (`SMFFormat.h#L140-L167`). `treetype*` → дефолтное дерево (`drawType`, health 5, mass 20, footprint 2×2), `geovent*` → `geoThermal`, `collisionVolume` игнорируется, иначе ошибка. `ypos`/`relativeSize` не используются; `rotation` → `short`, `FACING_SOUTH`.
    - **Старт-позиции:** `MapParser::GetStartPos` (`MapParser.cpp#L62-L79`) читает `teams[team].startPos.x/z`; `CGameSetup::LoadStartPositions` (`GameSetup.cpp#L262-L301`) грузит только при `Fixed`/`Random`, `teamStartNum` перемешивается от `setupText`; `PreGame::StartServer` (`PreGame.cpp#L300-L308`) читает их до инициализации MapOptions; `Spring.GetMapStartPositions` (`LuaSyncedRead.cpp#L1612-L1635`) обрывает обход на `return false`; `GetTeamStartPosition` (`LuaSyncedRead.cpp#L1594-L1610`).
    - **Старт-боксы:** `AllyTeam.h#L24-L28` (`startRect*` по умолчанию `(0,0)-(1,1)`), `AllyTeam.cpp#L18-L40` (парсинг `[ALLYTEAMn]`), `Team.cpp#L89-L115` (`ClampStartPosInStartBox`), `LuaSyncedRead.cpp#L1563-L1581` (`GetAllyTeamStartBox`), `LuaSyncedCtrl` `SetAllyTeamStartBox` (кламп `[0,1]`).
    - **Константы:** `LuaConstGame.cpp#L88-L99` (`Game.mapX = mapx/64`, `mapSizeX = mapx*8`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Map/SMF/SMFMapFile.cpp/.h`, `rts/Map/SMF/SMFFormat.h`, `rts/Map/SMF/SMFReadMap.cpp`, `rts/Sim/Features/FeatureHandler.cpp`, `FeatureDefHandler.cpp`, `rts/Map/MapParser.cpp`, `rts/Game/GameSetup.cpp`, `rts/Game/PreGame.cpp`, `rts/Sim/Misc/Team.cpp`, `AllyTeam.*`, `rts/Lua/LuaSyncedRead.cpp`, `LuaSyncedCtrl.cpp`, `LuaConstGame.cpp`.

    Статус: формат и правила загрузки — `VERIFIED_SOURCE`; примеры и поведение обрыва — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Game/Game.cpp#L725-L733`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L725-L733)
    - [`rts/Game/GameSetup.cpp#L262-L301`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L262-L301)
    - [`rts/Game/GameSetup.cpp#L282-L283`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L282-L283)
    - [`rts/Game/PreGame.cpp#L300-L308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L300-L308)
    - [`rts/Lua/LuaConstGame.cpp#L41-L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L41-L57)
    - [`rts/Lua/LuaConstGame.cpp#L88-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L88-L99)
    - [`rts/Lua/LuaSyncedRead.cpp#L1563-L1581`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1563-L1581)
    - [`rts/Lua/LuaSyncedRead.cpp#L1594-L1610`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1594-L1610)
    - [`rts/Lua/LuaSyncedRead.cpp#L1612-L1635`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1612-L1635)
    - [`rts/Map/MapParser.cpp#L62-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L62-L79)
    - [`rts/Map/SMF/SMFFormat.h#L140-L167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L140-L167)
    - [`rts/Map/SMF/SMFMapFile.cpp#L138-L165`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L138-L165)
    - [`rts/Map/SMF/SMFMapFile.cpp#L144-L164`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.cpp#L144-L164)
    - [`rts/Map/SMF/SMFMapFile.h#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFMapFile.h#L62)
    - [`rts/Map/SMF/SMFReadMap.cpp#L81-L102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L81-L102)
    - [`rts/Sim/Features/Feature.cpp#L241-L245`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L241-L245)
    - [`rts/Sim/Features/FeatureDefHandler.cpp#L129-L142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L129-L142)
    - [`rts/Sim/Features/FeatureDefHandler.cpp#L160-L205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L160-L205)
    - [`rts/Sim/Features/FeatureDefHandler.cpp#L227-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L227-L259)
    - [`rts/Sim/Features/FeatureDefHandler.cpp#L254-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L254-L259)
    - [`rts/Sim/Features/FeatureHandler.cpp#L64-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L64-L103)
    - [`rts/Sim/Misc/AllyTeam.cpp#L18-L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/AllyTeam.cpp#L18-L40)
    - [`rts/Sim/Misc/AllyTeam.h#L24-L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/AllyTeam.h#L24-L28)
    - [`rts/Sim/Misc/GlobalConstants.h#L114-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114-L116)
    - [`rts/Sim/Misc/Team.cpp#L105-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L105-L115)
    - [`rts/Sim/Misc/Team.cpp#L89-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L89-L115)
    - [`rts/Sim/Misc/TeamHandler.h#L110-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L110-L125)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт.
- [mapinfo.md](mapinfo.md) — поля `mapinfo.lua`, включая `teams`.
- [smf-format.md](smf-format.md) — формат SMF (фичи, заголовки).
- [heightmap-terrain.md](heightmap-terrain.md) — высоты и рельеф.
- [terrain-boundaries.md](terrain-boundaries.md) — лимиты и размеры.
- [game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — команды и старт-позиции.

## Следующий шаг

[Границы карты и предельные размеры →](terrain-boundaries.md)
