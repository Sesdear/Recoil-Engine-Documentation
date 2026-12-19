# `mapinfo.lua` и параметры карты

Страница описывает, что именно читает Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) из `mapinfo.lua` (а также legacy `.smd` через `maphelper`). Сначала — практическая проверка и таблицы полей, затем — какие поля игнорируются и внутреннее устройство чтения.

## Что это такое

`mapinfo.lua` выполняет двойную роль:

1. **Метаданные архива карты** — их читает `ArchiveScanner`: `name`, `shortname`, `version`, `description`, `modtype`, `depend`, `mapfile`, `replace`, ...
2. **Конфигурация карты** — её читает `CMapInfo`: `gravity`, `mapHardness`, `water`, `lighting`, `atmosphere`, `terrainTypes`, `teams`, `smf.*`, `pfs.qtpfsConstants`, `sound`.

`CMapInfo` не читает `name`/`version`/`shortname`/`depend`: человекочитаемое имя передаётся ему из `gameSetup->mapName`.

## Зачем это нужно

Через `mapinfo.lua` задают гравитацию, жёсткость грунта, воду, свет, атмосферу, типы местности и старт-позиции. Ошибка в имени ключа или типе значения означает, что параметр молча останется по умолчанию, поэтому полезно понимать, какие ключи реально читаются.

## Практическая проверка

1. Запустите карту с минимальным модом и проверьте загрузку: в `infolog.txt` не должно быть ошибок парсинга `mapinfo.lua`.
2. Проверьте значения из Lua:

```lua
Spring.Echo("gravity:", Game.gravity, "hardness:", Game.mapHardness, "mapDamage:", Game.mapDamage)
Spring.Echo("map options:", Spring.GetMapOptions and "доступны" or "нет")
```

3. Сверьтесь с таблицами ниже: если параметр не меняет поведение, возможно, он не читается движком (см. раздел «Чего движок не читает»).

## Как выбирается файл конфигурации

- Если в архиве карты есть `mapinfo.lua`, `MapParser` выполняет его.
- Иначе выполняется `maphelper/mapinfo.lua` из `maphelper.sdz`: он определяет, TDF это или Lua, и для `.smd` конвертирует TDF в Lua-таблицу через `parse_tdf_map.lua`.
- Перед выполнением в окружение Lua добавляются глобальные таблицы:
  - `Map.fileName` (имя файла карты), `Map.fullName` (полный путь/имя), `Map.configFile` (для `.smf` — `<каталог><база>.smd`, иначе сам путь);
  - `Spring.GetMapOptions` — доступна только в игре (`!UNITSYNC && !DEDICATED && !BUILDING_AI`), возвращает таблицу строк из `[GAME\MapOptions]`.
- `maphelper/mapinfo.lua` при наличии `mapInfo.defaultoptions` и `Spring.GetMapOptions` прогоняет таблицу через `applyopts.lua`, который переопределяет `voidwater/notdeformable/hardness/gravity/extractorradius/tidalstrength`, ветер и `water.damage` значениями MapOptions.
- `mapoptions.lua` в архиве карты читается лобби для генерации списка опций; движок его не исполняет как часть `CMapInfo`. Шаблон опций и дефолтов — `maphelper/setupopts.lua` и `maphelper/mapdefaults.lua`.

## Глобальные поля (`CMapInfo::ReadGlobal`)

Статус: `VERIFIED_SOURCE`.

| Ключ `mapinfo.lua` | Тип | По умолчанию | Примечание |
|---|---|---|---|
| `description` | string | `map.name` | Отображается в информации о карте; `map.name` — версионированное имя архива |
| `author` | string | `""` | |
| `maphardness` | number | `100.0` | Абсолютное значение минимум `0.001`; знак сохраняется (отрицательная жёсткость допустима). Влияет на силу кратеров через `typeHardness` |
| `notDeformable` | bool | `false` | При `true` `IMapDamage` использует `CDummyMapDamage`, все Lua-функции деформации возвращают без изменений |
| `gravity` | number | `130.0` | Положительное значение в эльмах/с²; преобразуется в `-gravity / GAME_SPEED²` (эльмы/кадр²), минимум `0.001`. Может быть переопределено modrule `system.forcedMapGravityStrength` |
| `tidalStrength` | number | `0.0` | Минимум `0` |
| `maxMetal` | number | `0.02` | Минимум `0`; сколько металла даёт значение `255` в metalmap |
| `extractorRadius` | number | `500.0` | Минимум `0`; радиус добычи по умолчанию для юнитов с `extractsMetal` |
| `voidAlphaMin` | number | `0.9` | Порог прозрачности/void-области (используется рендером) |
| `voidWater` | bool | `false` | Вода отключается, за картой рисуется void |
| `voidGround` | bool | `false` | Земля вне карты / void-земля |
| `autoShowMetal` | bool | `true` | GUI-настройка (показ металла на миникарте) |

### Метаданные архива (для лобби/поиска карт)

`ArchiveScanner` исполняет `mapinfo.lua` при сканировании архива; известные теги: `name` (обязателен), `shortname`, `version`, `mutator`, `game`, `shortgame`, `description`, `mapfile`, `modtype`, `depend`, `replace`, `onlyLocal`. Если `mapfile` не задан, движок ищет единственный `.smf` в архиве и предупреждает о медленной загрузке. `modtype = 3` — карта; `depend = {"Map Helper v1"}` — стандартная зависимость, добавляемая автоматически в любом случае.

## Атмосфера (`atmosphere`)

Статус: `VERIFIED_SOURCE`.

| Ключ | Тип | По умолчанию | Ограничения/примечание |
|---|---|---|---|
| `minWind`, `maxWind` | number | `5.0`, `25.0` | `>= 0`, `minWind <= maxWind`; загружаются в `envResHandler.LoadWind` |
| `fogStart`, `fogEnd` | number | `0.1`, `1.0` | Доли дистанции тумана |
| `fogColor` | float3 | `{0.7, 0.7, 0.8}` | |
| `skyColor` | float3 | `{0.1, 0.15, 0.7}` | |
| `skyBox` | string | `""` | Имя skybox-текстуры/архива |
| `skyDir` | — | — | `DEPRECATED`: никогда не использовался, заменён на `skyAxisAngle` |
| `skyAxisAngle` | float4 | `{FwdVector, 0.0}` | Ось (xyz нормализуется) и угол в радианах (w ограничивается `ClampRad`) |
| `sunColor` | float3 | `{1,1,1}` | |
| `cloudColor` | float3 | `{1,1,1}` | |
| `cloudDensity` | number | `0.5` | Минимум `0` |
| `fluidDensity` | number | `1.2 * 0.25` | Плотность воздуха для drag (кг/м³) |

## GUI и Splats

- `autoShowMetal` — см. выше.
- `splats.texScales` — float4, по умолчанию `{0.02, 0.02, 0.02, 0.02}`; `splats.texMults` — float4, по умолчанию `{1, 1, 1, 1}`. Могут меняться в runtime через `Spring.SetMapRenderingParams`.

## Трава (`grass` и `resources.grassBladeTex`)

Статус: `VERIFIED_SOURCE`.

| Ключ | По умолчанию |
|---|---|
| `grass.bladeWaveScale` | `1.0` (0 отключает вершинную анимацию) |
| `grass.bladeWidth` | `0.7` |
| `grass.bladeHeight` | `4.5` |
| `grass.bladeAngle` | `1.0` |
| `grass.maxStrawsPerTurf` | `150` |
| `grass.bladeColor` | `{0.10, 0.40, 0.10}` (код читает именно `bladeColor`; шаблон пишет `bladeColor`; `mapdefaults.lua` содержит иной набор ключей и не используется для этих полей) |
| `resources.grassBladeTex` | `""` → путь ищется с префиксом `maps/` при необходимости |

## Освещение (`lighting`)

Статус: `VERIFIED_SOURCE`.

| Ключ | По умолчанию | Примечание |
|---|---|---|
| `sunDir` | float4 `{0,1,2,1}` | Можно задать float3 — интенсивность (w) останется `1`; вектор нормализуется |
| `groundAmbientColor` | `{0.5,0.5,0.5}` | |
| `groundDiffuseColor` | `{0.5,0.5,0.5}` | |
| `groundSpecularColor` | `{0.1,0.1,0.1}` | |
| `groundShadowDensity` | `0.8` | clamp `[0,1]` |
| `unitAmbientColor` | `{0.4,0.4,0.4}` | |
| `unitDiffuseColor` | `{0.7,0.7,0.7}` | |
| `unitSpecularColor` | `= unitDiffuseColor` | |
| `unitShadowDensity` | `0.8` | clamp `[0,1]` |
| `specularExponent` | `100.0` | |

Шаблон `mapinfo_template.lua` также перечисляет `sunStartAngle`/`sunOrbitTime` (динамическое солнце), но `ReadLight()` этих полей не читает.

## Вода (`water`)

Статус: `VERIFIED_SOURCE`.

| Ключ | По умолчанию | Примечание |
|---|---|---|
| `fluidDensity` | `960 * 0.25 = 240` | кг/м³, используется в drag |
| `repeatX`, `repeatY` | `0` | 0 = авто-расчёт в рендерере воды |
| `damage` | `0` | Урон в секунду, умножается на `(UNIT_SLOWUPDATE_RATE / GAME_SPEED) = 0.5` для хранения за тик SlowUpdate. Влияет и на pathfinding: при больших значениях `waterDamageCost` падает, `noHoverWaterMove` включается |
| `absorb` | `{0,0,0}` | |
| `baseColor` | `{0,0,0}` | |
| `minColor` | `{0,0,0}` | |
| `ambientFactor` | `1.0` | |
| `diffuseFactor` | `1.0` | |
| `specularFactor` | `1.0` | |
| `specularPower` | `20.0` | |
| `planeColor` | `{0.0,0.4,0.0}` | Наличие ключа выставляет `hasWaterPlane = true` |
| `surfaceColor` | `{0.75,0.8,0.85}` | |
| `surfaceAlpha` | `0.55` | |
| `diffuseColor` | `{1,1,1}` | |
| `specularColor` | `= light.groundDiffuseColor` | |
| `fresnelMin`, `fresnelMax`, `fresnelPower` | `0.2`, `0.8`, `4.0` | |
| `reflectionDistortion` | `1.0` | |
| `blurBase`, `blurExponent` | `2.0`, `1.5` | |
| `perlinStartFreq`, `perlinLacunarity`, `perlinAmplitude` | `8.0`, `3.0`, `0.9` | |
| `windSpeed` | `1.0` | |
| `waveOffsetFactor` | `0.0` | |
| `waveLength` | `0.15` | |
| `waveFoamDistortion`, `waveFoamIntensity` | `0.05`, `0.5` | |
| `causticsResolution`, `causticsStrength` | `75.0`, `0.08` | |
| `texture` | `""` | Пусто → из `gamedata/resources.lua` `graphics.maps.watertex` или `bitmaps/ocean.jpg` |
| `foamTexture` | `""` | Пусто → `waterfoamtex` / `bitmaps/foam.jpg` |
| `normalTexture` | `""` | Пусто → `waternormaltex` / `bitmaps/waterbump_4tiles.dds`; `numTiles` clamp `[1,16]` (по умолчанию 4; если используется встроенная текстура — 4) |
| `caustics` | `nil` | Таблица имён текстур (индексы 1..N); иначе 32 дефолтных `bitmaps/caustics/causticXX.jpg` |
| `shoreWaves` | `true` | |
| `forceRendering` | `false` | Если `false`, вода не рисуется на картах без видимой воды (`HasVisibleWater`) |

Вода — **плоскость на высоте 0 эльмов**, это захардкожено в `CGround::GetWaterPlaneLevel()`; параметры `water` меняют только внешний вид/урон, не геометрию уровня.

## SMF-специфичные поля (`smf`, `resources`, `splats`)

Статус: `VERIFIED_SOURCE`.

| Ключ | Назначение |
|---|---|
| `smf.minHeight`, `smf.maxHeight` | Переопределение диапазона высот из `SMFHeader` (проверяется только наличие ключа, а не значение; `0` — валидное переопределение) |
| `smf.minimapTex`, `smf.metalmapTex`, `smf.typemapTex`, `smf.grassmapTex` | Override-текстуры: миникарта (обычная картинка), info-map'ы (grayscale тех же размеров) |
| `smf.smtFileName0`, `smtFileName1`, ... | Замена имён `.smt` в списке SMF (только если число имён совпадает с `numTileFiles`) |
| `resources.detailTex` | Main detail texture; default из `resources.lua` `graphics.maps.detailtex` / `bitmaps/detailtex2.bmp` |
| `resources.specularTex`, `grassShadingTex`, `skyReflectModTex`, `detailNormalTex`, `lightEmissionTex`, `parallaxHeightTex` | SSMF-текстуры/моды (см. [texture-maps-water-lighting.md](texture-maps-water-lighting.md)) |
| `resources.splatDetailTex`, `splatDistrTex` | Пара splat-текстур (интенсивность + распределение по каналам) |
| `resources.splatDetailNormalTex1..4` (или `splatDetailNormalTex` массив), `.alpha` / `splatDetailNormalDiffuseAlpha` | Нормали-детали (DNTS, до 4 штук); альфа как diffuse |
| `resources.grassBladeTex` | Текстура травинок (см. `grass`) |

Имена ресурсов ищутся по `SPRING_VFS_ZIP`; если файл не найден в VFS, добавляется префикс `maps/`. При отсутствии/ошибке загрузки применяются fallback-текстуры с предупреждением (specular — белая, `splatDetail` — серый `127`, `splatDistr` — красный `(255,0,0,0)`, `detail` — `(127,127,127,0)`).

## Типы местности (`terrainTypes`)

Статус: `VERIFIED_SOURCE`.

Доступно ровно 256 типов (`0..255`); для каждого:

| Ключ | По умолчанию | Примечание |
|---|---|---|
| `name` | `"Default"` | |
| `hardness` | `1.0` | Минимум `0.001`; множитель к `mapHardness` при деформации |
| `receiveTracks` | `true` | Разрешение следов гусениц/декалей |
| `moveSpeeds.tank` | `1.0` | Множитель скорости для class Tank, `>= 0` |
| `moveSpeeds.kbot` | `1.0` | KBot |
| `moveSpeeds.hover` | `1.0` | Hover |
| `moveSpeeds.ship` | `1.0` | Ship |

Legacy `.smd` конвертирует секции `[TerrainTypeN]` (с `<class>MoveSpeed`) в `terrainTypes[N].moveSpeeds` автоматически.

## Константы QTPFS (`pfs.qtpfsConstants`)

Статус: `VERIFIED_SOURCE`.

| Ключ | По умолчанию |
|---|---|
| `layersPerUpdate` | `5` |
| `maxTeamSearches` | `25` |
| `minNodeSizeX`, `minNodeSizeZ` | `8`, `8` |
| `maxNodeDepth` | `16` |
| `numSpeedModBins` | `10` |
| `minSpeedModVal`, `maxSpeedModVal` | `0.0`, `2.0` |
| `maxNodesSearched` | `0` |
| `maxRelativeNodesSearched` | `0.0` |

`legacyConstants` в структуре объявлены пустыми и не читаются. Подробнее — [pathfinding/performance.md](../pathfinding/performance.md).

## Звук карты (`sound`)

Статус: `PARTIAL` — см. замечание ниже.

`ReadSound()` (только при сборке со звуком) читает `sound.preset` (имя пресета EAX из `rts/System/Sound/OpenAL/EFXPresets.cpp`, по умолчанию `"default"`) и `sound.passfilter` (float-параметры фильтра OpenAL: `gainlf`, `gainhf`, ...), скомпилированные в `efxprops`. Однако:

- строка `soundTable.SubTable("reverb");` отбрасывает результат, а следующий цикл снова перебирает `filterTable`, поэтому таблица `sound.reverb` в этом commit фактически **не читается** (`PARTIAL`/баг);
- в шаблоне карты `sound.reverb` документирован, но полагаться на него нельзя; меняйте пресет через `/tset snd_eaxpreset <name>` и фильтр через `/tset snd_filter gainlf gainhf`.

## Старт-позиции (`teams`)

`teams` читает не `CMapInfo`, а `MapParser::GetStartPos` при загрузке старт-позиций и `Spring.GetMapStartPositions`. Формат:

```lua
teams = {
    [0] = { startPos = { x = 1024, z = 1024 } },
    [1] = { startPos = { x = 4096, z = 4096 } },
}
```

Читаются только `startPos.x` и `startPos.z` в мировых эльмах; `y` не читается. `Spring.GetMapStartPositions` возвращает таблицу, индексированную номером команды (`0..MAX_TEAMS-1`), обрываясь на первом отсутствующем `startPos` из-за `return false` в колбэке. Подробнее — [features-start-positions.md](features-start-positions.md).

## Чего движок не читает из `mapinfo.lua`

- `name`, `shortname`, `version` — используются только `ArchiveScanner` для имени/версии архива; `CMapInfo` берёт имя карты из старт-скрипта.
- `custom` (например, `custom.fog`, `custom.precipitation` из шаблона) — движком не обрабатывается; это соглашение для Lua-гаджетов/карт.
- `mutator`, `mapfile`, `depend`, `replace` — метаданные архива, не поля `CMapInfo`.
- `lighting.sunStartAngle`, `lighting.sunOrbitTime` — не читаются `ReadLight()`.
- `resources.grassBladeTex` читается в `ReadGrass`; часть полей `mapdefaults.lua` (например `grassBladeWaveScale`, `grassBladeWidth`) — это только справочник для лобби, а не имена, которые читает `CMapInfo` (последний читает `grass.bladeWaveScale` и т.д.).
- `sound.reverb` — не читается из-за бага (см. выше).

## Пример

См. [examples/mapinfo.lua](examples/mapinfo.lua) и шаблон движка `mapinfo_template.lua`. Практический минимальный пример и пошаговое создание карты — в [map-creation.md](map-creation.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Параметр «не действует» | Опечатка в ключе или ключ не читается движком (см. раздел выше) | Сверьтесь с таблицами; проверьте регистр/вложенность |
| `mapinfo.lua` падает в unitsync, но работает в игре (или наоборот) | Использование `Spring.GetMapOptions()` в расчётах, доступных только в игре | Не используйте MapOptions для `teams`/загрузки в unitsync |
| `water.level`/локальный уровень не работает | Вода — плоскость `y=0`; параметры `water` меняют только вид/урон | См. [custom-terrain.md](custom-terrain.md) |
| `smf.minHeight = 0` переопределяет высоты | Проверяется факт наличия ключа `minHeight`, а не значение | Уберите ключ, если не хотите override |
| `smf.minHeight`/`maxHeight` задают одинаковые значения, рельеф плоский | Все высоты сжимаются в один диапазон | Задайте разные `minHeight`/`maxHeight` или уберите override |
| `smf.smtFileName0` игнорируется | Число имён не совпало с `numTileFiles` | Задайте ровно столько имён `smtFileName0..N`, сколько файлов в SMF |
| `sound.reverb` не действует | Баг pinned commit: `SubTable("reverb")` отбрасывается | Используйте `sound.preset`/`passfilter` или `/tset snd_eaxpreset` |
| `sunStartAngle`/`sunOrbitTime` не работают | `ReadLight()` их не читает | Управляйте солнцем из Lua (`SetSunDirection`) |
| `grass.bladeWaveScale` не действует | Поле должно быть внутри таблицы `grass`, а не `resources`/`mapdefaults` | Перенесите ключи в `grass = { ... }` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Чтение:** `MapParser.cpp#L19-L79` (выбор `mapinfo.lua`/`maphelper`, `Map.*`, `Spring.GetMapOptions`, `GetStartPos`); `ArchiveScanner.cpp#L74-L87`, `#L740-L798` (метаданные, `mapfile`/`mapinfo.lua`); `maphelper/mapinfo.lua#L53-L103` (TDF/Lua, `defaultoptions`/`applyopts`); `applyopts.lua#L98-L186` (переопределения MapOptions); `MapOptions.lua#L14-L20`, `setupopts.lua#L179-L286`.
    - **`CMapInfo::ReadGlobal` (`MapInfo.cpp#L90-L117`):** `description`, `author` (default `map.name`), `maphardness` (default 100, `abs` min 0.001, знак сохраняется), `notDeformable` (false), `gravity` (130 → `-gravity / GAME_SPEED²`), `tidalStrength` (0), `maxMetal` (0.02), `extractorRadius` (500), `voidAlphaMin` (0.9), `voidWater`/`voidGround` (false), `autoShowMetal` (true).
    - **`ReadAtmosphere` (`#L128-L173`):** `minWind`/`maxWind` (5/25, `>=0`, `min<=max`), `fogStart`/`fogEnd` (0.1/1.0), `fogColor`/`skyColor`/`sunColor`/`cloudColor`, `skyBox`, `skyDir` deprecated (заменён `skyAxisAngle`), `skyAxisAngle` (float4, `ClampRad`), `cloudDensity` (0.5), `fluidDensity` (`1.2*0.25`).
    - **`ReadGrass` (`#L185-L200`):** `bladeWaveScale` 1, `bladeWidth` 0.7, `bladeHeight` 4.5, `bladeAngle` 1, `maxStrawsPerTurf` 150, `bladeColor` `{0.10,0.40,0.10}`, `resources.grassBladeTex`.
    - **`ReadLight` (`#L202-L226`):** `sunDir` (float4 `{0,1,2,1}`), `groundAmbientColor` `{0.5,0.5,0.5}` (default), `groundDiffuseColor` `{0.5,0.5,0.5}`, `groundSpecularColor` `{0.1,0.1,0.1}`, `groundShadowDensity` 0.8, `unitAmbientColor` `{0.4,0.4,0.4}`, `unitDiffuseColor` `{0.7,0.7,0.7}`, `unitSpecularColor` = unitDiffuse, `unitShadowDensity` 0.8, `specularExponent` 100. `sunStartAngle`/`sunOrbitTime` не читаются.
    - **`ReadWater` (`#L229-L338`):** все поля таблицы выше; `damage` умножается на `UNIT_SLOWUPDATE_RATE / GAME_SPEED = 0.5`; `planeColor` выставляет `hasWaterPlane`; `normalTexture.numTiles` clamp `[1,16]` (4 для встроенной); `caustics` — таблица имён или 32 дефолта; `forceRendering` default false.
    - **`ReadSMF`/`ReadResources`/`ReadSplat` (`#L354-L480`):** `smf.minHeight/maxHeight` (проверка `KeyExists`), `minimapTex`/`metalmapTex`/`typemapTex`/`grassmapTex`, `smtFileName0..N`; `resources.*`; `splats.texScales/texMults` (default 0.02/1); `terrainTypes` (256 шт., `tank/kbot/hover/shipSpeed` default 1, `receiveTracks` default true, `hardness` default 1 min 0.001); `pfs.qtpfsConstants`; `legacyConstants` пустые.
    - **`ReadSound` (`#L482-L543`):** `sound.preset` (имя в `eaxPresets`, default `"default"`), `sound.passfilter` (`gainlf`/`gainhf`); баг: `soundTable.SubTable("reverb")` отбрасывает результат, следующий цикл читает `filterTable` (фактически reverb не читается).
    - **`applyopts.lua` (`#L98-L186`):** переопределяет `voidwater/notdeformable/hardness/gravity/extractorradius/tidalstrength`, ветер, `water.damage` значениями `[GAME\MapOptions]`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Map/MapInfo.cpp`, `MapInfo.h`, `rts/Map/MapParser.cpp`, `rts/System/FileSystem/ArchiveScanner.cpp`, `cont/base/maphelper/maphelper/{mapinfo,parse_tdf_map,applyopts,setupopts,mapdefaults}.lua`, `cont/base/maphelper/MapOptions.lua`, `rts/Game/GameSetup.cpp`, `rts/Lua/LuaSyncedRead.cpp`. Ссылки на строки — в C++-блоке выше.

    Статус: читаемые поля и значения по умолчанию — `VERIFIED_SOURCE`; баг `sound.reverb` — `VERIFIED_SOURCE`/`PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`cont/base/maphelper/MapOptions.lua#L14-L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/MapOptions.lua#L14-L20)
    - [`cont/base/maphelper/maphelper/applyopts.lua#L98-L186`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/applyopts.lua#L98-L186)
    - [`cont/base/maphelper/maphelper/mapdefaults.lua#L85-L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/mapdefaults.lua#L85-L90)
    - [`cont/base/maphelper/maphelper/mapinfo.lua#L53-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/mapinfo.lua#L53-L103)
    - [`cont/base/maphelper/maphelper/mapinfo.lua#L92-L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/mapinfo.lua#L92-L97)
    - [`cont/base/maphelper/maphelper/parse_tdf_map.lua#L31-L66`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/parse_tdf_map.lua#L31-L66)
    - [`cont/base/maphelper/maphelper/setupopts.lua#L179-L286`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/maphelper/maphelper/setupopts.lua#L179-L286)
    - [`cont/base/springcontent/mapgenerator/mapinfo_template.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/mapgenerator/mapinfo_template.lua)
    - [`cont/base/springcontent/mapgenerator/mapinfo_template.lua#L145-L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/mapgenerator/mapinfo_template.lua#L145-L162)
    - [`cont/base/springcontent/mapgenerator/mapinfo_template.lua#L239-L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/mapgenerator/mapinfo_template.lua#L239-L252)
    - [`cont/base/springcontent/mapgenerator/mapinfo_template.lua#L40-L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/mapgenerator/mapinfo_template.lua#L40-L95)
    - [`rts/Game/Game.cpp#L269-L271`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L269-L271)
    - [`rts/Game/Game.cpp#L738-L739`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L738-L739)
    - [`rts/Game/GameSetup.cpp#L647`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L647)
    - [`rts/Lua/LuaSyncedRead.cpp#L1617-L1635`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1617-L1635)
    - [`rts/Lua/LuaSyncedRead.cpp#L1620-L1632`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1620-L1632)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4308-L4370`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4308-L4370)
    - [`rts/Map/Ground.h#L23-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Ground.h#L23-L38)
    - [`rts/Map/MapDamage.cpp#L18-L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L32)
    - [`rts/Map/MapInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp)
    - [`rts/Map/MapInfo.cpp#L101-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L101-L103)
    - [`rts/Map/MapInfo.cpp#L128-L173`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L128-L173)
    - [`rts/Map/MapInfo.cpp#L145-L147`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L145-L147)
    - [`rts/Map/MapInfo.cpp#L176-L183`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L176-L183)
    - [`rts/Map/MapInfo.cpp#L185-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L185-L200)
    - [`rts/Map/MapInfo.cpp#L191-L196`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L191-L196)
    - [`rts/Map/MapInfo.cpp#L202-L226`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L202-L226)
    - [`rts/Map/MapInfo.cpp#L229-L338`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L229-L338)
    - [`rts/Map/MapInfo.cpp#L237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L237)
    - [`rts/Map/MapInfo.cpp#L35-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L35-L44)
    - [`rts/Map/MapInfo.cpp#L354-L430`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L354-L430)
    - [`rts/Map/MapInfo.cpp#L432-L458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L432-L458)
    - [`rts/Map/MapInfo.cpp#L460-L480`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L460-L480)
    - [`rts/Map/MapInfo.cpp#L482-L543`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L482-L543)
    - [`rts/Map/MapInfo.cpp#L515-L541`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L515-L541)
    - [`rts/Map/MapInfo.cpp#L90-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L90-L117)
    - [`rts/Map/MapInfo.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.h)
    - [`rts/Map/MapInfo.h#L31-L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.h#L31-L32)
    - [`rts/Map/MapParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp)
    - [`rts/Map/MapParser.cpp#L19-L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L19-L37)
    - [`rts/Map/MapParser.cpp#L24-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L24-L35)
    - [`rts/Map/MapParser.cpp#L37-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L37-L45)
    - [`rts/Map/MapParser.cpp#L47-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L47-L53)
    - [`rts/Map/MapParser.cpp#L62-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapParser.cpp#L62-L79)
    - [`rts/Map/SMF/SMFGroundTextures.cpp#L126-L150`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFGroundTextures.cpp#L126-L150)
    - [`rts/Map/SMF/SMFReadMap.cpp#L146-L147`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L146-L147)
    - [`rts/Map/SMF/SMFReadMap.cpp#L192-L357`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFReadMap.cpp#L192-L357)
    - [`rts/Sim/Misc/ModInfo.cpp#L204-L205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L204-L205)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L158-L163)
    - [`rts/Sim/Units/Unit.cpp#L1293-L1308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1293-L1308)
    - [`rts/System/FileSystem/ArchiveScanner.cpp#L180-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L180-L200)
    - [`rts/System/FileSystem/ArchiveScanner.cpp#L74-L87`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L74-L87)
    - [`rts/System/FileSystem/ArchiveScanner.cpp#L752-L761`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L752-L761)
    - [`rts/System/FileSystem/ArchiveScanner.cpp#L784-L797`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L784-L797)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L337-L355`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L337-L355)

## Связанные материалы

- [maps/index.md](index.md) — обзор карт.
- [map-creation.md](map-creation.md) — практическое создание карты.
- [smf-format.md](smf-format.md) — бинарный формат SMF/SMT.
- [heightmap-terrain.md](heightmap-terrain.md) — heightmap и рельеф.
- [texture-maps-water-lighting.md](texture-maps-water-lighting.md) — текстуры, вода, свет.
- [features-start-positions.md](features-start-positions.md) — `teams` и старт-боксы.
- [audio/index.md](../audio/index.md) — EFX-пресет карты.

## Следующий шаг

[Создание карты с нуля →](map-creation.md)
