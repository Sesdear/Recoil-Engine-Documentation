# Уровень 1: контент и ассеты

Как модели, текстуры, звуки, скрипты, дефы и карты влияют на время загрузки и
производительность Recoil Engine 2026.11.11. Реальные измерения не выполнялись;
даны проверяемые по исходникам факторы и методика их измерения.

## Общая модель: что влияет на симуляцию, а что только на рендер

| Контент | Влияние на симуляцию (synced) | Влияние на рендер/UI (unsynced) | Статус |
|---|---|---|---|
| `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `MoveDefs` | Да: здоровье, оружие, движение, коллизии, стоимость | Косвенно (отрисовка, UI) | `VERIFIED_SOURCE` |
| Модели (`objects3d/*`) | Геометрия используется для collision volume/selection по умолчанию | Да: вершины, куски, VBO/текстуры | `VERIFIED_SOURCE` |
| Текстуры | Обычно нет (synced-логика не читает пиксели) | Да: GPU, память, выборка, альфа | `PARTIAL` (визуальные текстуры не участвуют в sim-расчётах; карта/дефы могут задавать параметры) |
| Звуки | Нет | Аудио-поток, голоса, декодирование | `PARTIAL` |
| Lua-скрипты (`LuaRules`, `LuaGaia`) | Да, synced-часть | Да, unsynced-часть | `VERIFIED_SOURCE` |
| `LuaUI`/виджеты | Нет напрямую, но могут отправлять приказы/команды | Да | `VERIFIED_SOURCE` |
| Карта (SMF/SMT, `mapinfo.lua`) | Да: высоты, типы, металл, старт-позиции, деформация | Да: тайлы, миникарта, сплаты, вода, трава | `VERIFIED_SOURCE` |

> Для мультиплеера контент игры/зависимостей/карты должен быть идентичен у всех
> клиентов; проверка архивов идёт по SHA-512-чексуммам (см.
> [../file-formats/archives.md](../file-formats/archives.md)). Отсутствие модели
> с 2025.01 приводит к ошибке загрузки, чтобы не допустить desync
> ([`changelog-2025-01-6.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L5-L9)).

## Модели

- Форматы: `.s3o`, `.3do`, `.gltf`/`.glb`, а также Assimp-whitelist (`3ds`,
  `dae`, `lwo`, `obj`, `blend`) — см. [../file-formats/models.md](../file-formats/models.md).
- Поиск: если расширение не указано, `CModelLoader::FindModelPath` перебирает
  парсеры в порядке регистрации (`3do`, `s3o`, `gltf`, `glb`, затем Assimp) и
  ищет в `objects3d/` ([`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L180-L214)).
- **Число pieces.** Лимит `MAX_PIECES_PER_MODEL = 65534` (было 255 до 2025.04),
  но changelog прямо предупреждает: даже сотни pieces дают «terrible
  performance», используйте только при необходимости
  ([`3DModelDefs.hpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9),
  [`changelog-2025-04.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L54-L59)).
- **Число моделей.** `MAX_MODEL_OBJECTS = 3840`; при исчерпании пула движок
  логирует ошибку и возвращает dummy-модель
  ([`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L348-L353)).
- **Нормали и тангенты.** S3O вычисляет тангенты (`SetVertexTangents`), Assimp
  и glTF требуют/генерируют тангенты; для glTF/GLB без `TANGENT` пишется
  предупреждение один раз на модель/примитив (PR 3761). Нулевые нормали в
  non-3DO моделях проверяются `CheckPieceNormals` (DEBUG-сообщение)
  ([`S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L197-L259),
  [`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L112-L147)).
- **Рендер моделей.** Модели загружаются в общий VAO/VBO (`S3DModelVAO`,
  `VBO:ModelsVBO`), инстансингом и батчингом; в 2026.09 элемент `ModelsVBO`
  стал 80 байт вместо 76, а glTF получил `COLOR_0` (атрибут 15) — при
  собственном шейдере это нужно учитывать
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L11-L12),
  [`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L105-L108)).
- **LOD.** Удалён в 2025.01: LOD-биллбордов больше нет, `UnitLodDist` помечен
  `deprecated=1` ([`migrating-from-spring.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/migrating-from-spring.md#L194-L197),
  [`ModelDrawerData.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerData.cpp#L3)).
- **Предзагрузка.** `PreloadModels` (default 1) включает предзагрузку моделей;
  `CModelLoader::PreloadModel` ставит загрузку в `ThreadPool`, если потоки есть
  ([`WorldDrawer.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L56),
  [`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L217-L243)).

**Как измерять:** время загрузки (infolog/`Spring.TimeCheck`), размер VBO и
число моделей/кусков, GPU-время отрисовки через Tracy GPU zones, сравнение
сценариев разной сложности моделей при одинаковом числе юнитов
(`../../benchmarks/scenarios/complex-models.md`).

## Текстуры и атласы

- Загрузка `.dds` идёт через `nv_dds` на не-headless сборках; остальные форматы
  — через DevIL/OpenIL. Поддерживаемые форматы и ограничения:
  [../file-formats/textures.md](../file-formats/textures.md).
- **Размер и сжатие.** DXT/BC-сжатие снижает VRAM и bandwidth; BC7 нельзя
  перевернуть при загрузке и движок пишет info-уведомление (PR 3826). DDS в
  headless не декодируется — создаётся dummy-битмап
  ([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1242-L1287)).
- **Mipmaps и фильтрация.** `CBitmap::CreateMipMapTexture`, `TextureCreationParams`
  управляют mipmap-фильтрацией и анизотропией; `Sprite`/Lua-текстуры могут
  задавать опции (например `m` отключает trilinear, см. 2025.01 changelog).
- **Атласы.** Размер атласов ограничен `MaxTextureAtlasSizeX/Y` (default 4096)
  ([`TextureAtlas.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L25-L26));
  `--textureatlas` дампит атласы в `textureatlasN.tga`
  ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L137)).
- **Пул битмапов.** `TextureMemPoolSize` (default 512) задаёт пул памяти для
  запросов `Bitmap`; `0` отключает пул
  ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112)).
- **S3O-текстуры.** Для S3O две текстуры: `tex1` (RGB + alpha как teamcolor) и
  `tex2` (glow/reflectivity/alpha); отсутствие `tex1` даёт warning и dummy-пиксель
  ([`S3OTextureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L110-L180)).
- **Альфа-блендинг и overdraw.** Полупрозрачные и двухсторонние поверхности
  увеличивают overdraw; порядок и батчинг зависят от шейдера/буфера. Проверяйте
  GPU-зоны и `Draw` таймеры, а не только число треугольников.
- **Память.** В Tracy-сборках доступны графики `VRAM: textures`, `VRAM: buffers`,
  `VRAM: renderbuffers`, `VRAM: driver used` (PR 3576) — см.
  [profiling.md](profiling.md).

## Звуки

- Форматы: WAV PCM (8/16-bit mono/stereo), OGG Vorbis, MP3; подробности и
  загрузчики — [../file-formats/audio.md](../file-formats/audio.md).
- Звуки описываются `gamedata/sounds.lua` (`SoundItems`: `file`, `gain`, `pitch`,
  `maxconcurrent`, `priority`, `maxdist`, `rolloff`, `in3d`, `looptime` и др.;
  см. [`sounds.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sounds.lua)).
- Неудачные файлы кэшируются в `failureSet`, чтобы не пытаться декодировать их
  повторно ([`Sound.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1050-L1100)).
- В `headless`/`NullSound` звук не воспроизводится; в dedicated звука нет.
- Измерение: аудио-поток/задержка декодирования, число одновременных голосов,
  `maxconcurrent`; инструменты — Tracy + системный профилировщик; `LogSections=Sound`
  для диагностики загрузки.

## Дефы, скрипты и Lua

- Defs (`UnitDefs`, `WeaponDefs`, `FeatureDefs`, `MoveDefs`, `ArmorDefs`)
  загружаются из `gamedata/defs.lua` парсерами `LuaParser`; `Spring.TimeCheck`
  в `defs.lua` пишет таймеры загрузки в infolog
  ([`defs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L33-L45)).
- Удалённые/устаревшие теги (например `tdfID` в weapon defs с 2025.01,
  `^123`-текстуры иконок с 2025.06) не должны использоваться в новом контенте.
- Скрипты юнитов: COB (`scripts/*.cob`) и Lua Unit Scripts (LUS). Lua-скрипты
  исполняются в synced-потоке и влияют на sync; тяжёлые циклы/аллокации в
  per-frame callin'ах — типичная причина падения sim-производительности
  ([level2-lua.md](level2-lua.md)).
- `LuaRules` synced + unsynced, `LuaGaia` synced + unsynced, `LuaUI` widgets;
  см. [../lua/index.md](../lua/index.md) и [../lua/memory-gc.md](../lua/memory-gc.md).

## Карты

- SMF/SMT: размер heightmap `(mapx+1)*(mapy+1)`, `Game.mapSizeX = mapx * 8`;
  `mapx`/`mapy` рекомендуется делать кратными 128 (см.
  [../maps/smf-format.md](../maps/smf-format.md)).
- SMT-тайлы 32×32 DXT1 (680 байт/тайл), миникарта 699048 байт; альтернативно
  текстуры могут переопределяться `mapinfo.smf.*Tex`.
- `GrassDetail` (default 7), `Water` (default 1), `Shadows`, `ROAM`
  (default 1) — визуальные настройки, влияющие на стоимость кадра; см.
  [level3-engine-settings.md](level3-engine-settings.md).
- `modinfo.lua`/`mapinfo.lua` и VFS-режимы: [../file-formats/maps.md](../file-formats/maps.md).

## Практический чек-лист контента

1. Не плодить модели с сотнями pieces без необходимости.
2. Использовать DDS/BC-сжатие и разумные размеры текстур; проверять атласы.
3. Следить за `MaxParticles`, числом одновременно живущих снарядов/эффектов.
4. Не держать в hot path Lua обращения к `UnitDefs[id].customParams` и
   пересоздание таблиц (кэшируйте — см. [level2-lua.md](level2-lua.md)).
5. Проверять загрузку с `LogSections=Model,Piece,Texture,VFS,ArchiveScanner`.
6. Для сравнения вариантов контента использовать одинаковый сценарий из
   `../../benchmarks/scenarios/static-units.md` и один и тот же
   движок/настройки.

## Ограничения

- Влияние контента зависит от игры, карты, драйвера и разрешения; цифры
  «сколько юнитов выдержит» без измерений не приводятся (`PARTIAL`).
- Headless-сборка не показывает стоимость рендера моделей/текстур; для неё
  нужны обычная сборка или `--background-window`.

## Типичные ошибки

| Ошибка | Почему плохо | Как правильно |
|---|---|---|
| Сотни pieces у модели «на всякий случай» | Changelog прямо предупреждает о «terrible performance» даже при сотнях pieces | Держите число pieces минимальным; используйте `MAX_PIECES_PER_MODEL = 65534` как предел, а не цель |
| Текстуры без сжатия и огромные атласы | Больше VRAM и bandwidth, атлас ограничен `MaxTextureAtlasSizeX/Y` (4096) | DDS/BC-сжатие, разумные размеры, проверка размера атласа |
| Забыть про `tex1` у S3O | Отсутствие `tex1` даёт warning и dummy-пиксель | Проверяйте две текстуры S3O (`tex1`, `tex2`) |
| Ждать влияния `GrassDetail`/`Shadows` в headless | Это визуальные настройки | Тестируйте рендер-настройки на графической сборке |
| Править defs без перезагрузки/пересборки архива | Старые/VFS-кэшированные данные | Перепакуйте архив/используйте изоляцию данных |
| Хранить в hot path обращения к `UnitDefs[id].customParams` | Каждое обращение к `customParams` строит таблицу | Кэшируйте значения при инициализации |

## Связанные материалы

- [../file-formats/models.md](../file-formats/models.md),
  [../file-formats/textures.md](../file-formats/textures.md),
  [../file-formats/audio.md](../file-formats/audio.md)
- [../maps/smf-format.md](../maps/smf-format.md)
- [level2-lua.md](level2-lua.md), [profiling.md](profiling.md)
- `../../benchmarks/scenarios/complex-models.md`

## Следующий шаг

Перейдите к оптимизации Lua-кода: [Уровень 2: оптимизация Lua](level2-lua.md).

??? info "Источники и проверка достоверности"

    Исходники pinned commit: `rts/Rendering/Models/*`, `rts/Rendering/Textures/*`,
    `rts/System/Sound/*`, `cont/base/springcontent/gamedata/defs.lua`,
    `doc/site/content/changelogs/*`. Статусы: архитектурные утверждения —
    `VERIFIED_SOURCE`; оценки влияния на производительность — `PARTIAL` (не
    измерялись).
