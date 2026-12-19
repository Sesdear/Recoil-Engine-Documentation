# Редакторы моделей и карт

Подтверждённые подходы и инструменты для создания моделей и карт под Recoil
Engine 2026.11.11. Встроенных редакторов моделей/карт в движке нет; ниже
перечислены поддерживаемые форматы и внешние инструменты. Внешние инструменты
помечены `EXTERNAL`; они не входят в репозиторий движка и не проверялись в
этом окружении (`DOCUMENTED`/`PARTIAL`).

## Модели

Движок читает (см. [../file-formats/models.md](../file-formats/models.md)):

- S3O (`.s3o`) — родной формат;
- 3DO (`.3do`) — legacy;
- glTF 2.0 (`.gltf`, `.glb`) — добавлен в 2025.06;
- Assimp-whitelist: `.3ds`, `.dae`, `.lwo`, `.obj`, `.blend`.

FBX/STL и другие форматы Assimp не входят в whitelist и движком как модели не
загружаются (`VERIFIED_SOURCE`: `CheckAssimpWhitelist` в `IModelParser.cpp`).

### Внешние инструменты (из `doc/site/content/docs/guides/tools.md`)

| Инструмент | Ссылка | Назначение |
|---|---|---|
| S3O Kit (Blender add-on) | <https://github.com/ChrisFloofyKitsune/s3o-blender-tools> | Импорт/экспорт `.s3o` в Blender |
| Skeletor S3O | <https://github.com/Beherith/Skeletor_S3O> | Анимация S3O в Blender и экспорт кода для unit script |
| Upspring | <https://github.com/techannihilation/upspring> | Редактирование/просмотр `.s3o` |
| Blender | <https://www.blender.org/> | Универсальный 3D-редактор; экспорт в glTF/GLB или через аддоны S3O |

Дополнительные материалы в документации движка:
[`../models/blender-workflow.md`](../models/blender-workflow.md),
[`../models/s3o-editor-guide.md`](../models/s3o-editor-guide.md),
[`../models/s3o-tools.md`](../models/s3o-tools.md),
[`../models/model-pieces.md`](../models/model-pieces.md).

### Особенности glTF/GLB и S3O

- glTF-материалы/встроенные PBR-текстуры не используются; текстуры задаются
  через метаданные `tex1`/`tex2` (Lua-файл `<model>.lua` или `extras` сцены) и
  путь `unittextures/` ([`GLTFParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L292-L370)).
- `s3ocompat = true` включает S3O-совместимую смену осей; в 2025.06 помечен
  как экспериментальный, в 2026.09 у GLTF/GLB с этим флагом изменена
  ориентация анимаций (Y/Z swapped) — проверяйте модели.
- `MAX_PIECES_PER_MODEL = 65534` (но сотни pieces не рекомендуются по
  производительности), `MAX_MODEL_OBJECTS = 3840`.
- S3O-спецификация и структуры — в
  [../models/s3o-spec.md](../models/s3o-spec.md) и
  [`s3o.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h).

### Скрипты репозитория

- `tools/scripts/obj2lua.lua` — конвертер Wavefront OBJ/MTL в «custom Spring
  LUA format» (заголовок файла; не проверялся; современный движок читает OBJ
  через Assimp, но скрипт может быть полезен для legacy-пайплайнов).
- `tools/scripts/cob_fixer.py` — правка COB-скриптов (Python 2; не проверялся).

## Карты

Форматы: SMF + SMT + SMD/`mapinfo.lua` (см. [../file-formats/maps.md](../file-formats/maps.md),
[../maps/smf-format.md](../maps/smf-format.md), [../maps/map-creation.md](../maps/map-creation.md)).

### Внешние инструменты (из `doc/site/content/docs/guides/tools.md`)

| Инструмент | Ссылка | Назначение |
|---|---|---|
| PyMapConv (`springrts_smf_compiler`) | <https://github.com/Beherith/springrts_smf_compiler> | Компиляция карты (heightmap/текстуры/features) в SMF/SMT |
| SpringBoard | <https://github.com/Spring-SpringBoard/SpringBoard-Core> | Редактор карт и сценариев |

### Генерация карт в движке

- `rts/Map/Generation/BlankMapGenerator.cpp` — не редактор, а генератор
  «пустой» карты в памяти (`CVirtualArchive`) при `GAME\InitBlank=1` или
  ненулевом `GAME\MapSeed`. Параметры берутся из `[MAPOPTIONS]`:
  `blank_map_x`/`blank_map_y`/`blank_map_height`/`blank_map_color_r/g/b`
  (и legacy `new_map_*`), а также `blank_map_maxmetal`,
  `blank_map_extractorradius`, `blank_map_splat*` (см. PR-заметки
  `doc/pr-changelogs/3506.md`, changelog 2026.07)
  ([`BlankMapGenerator.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/Generation/BlankMapGenerator.cpp#L45-L120)).
  Это удобно для тестовых карт без внешнего редактора, но не заменяет
  полноценный редактор.
- `CBlankMapGenerator::Generate` создаёт `maps/generated.smf`,
  `mapinfo.lua`, `maps/generated.smt`; `WriteToFile()` (закомментирован в
  Generate) умеет сохранить `.sdz`.

## Ограничения

- Внешние инструменты (Blender-аддоны, PyMapConv, SpringBoard, Upspring) не
  поставляются с движком; актуальность их версий для 2026.11.11 не проверялась.
- Документация движка не содержит встроенного редактора карт/моделей;
  любые «редакторы» — внешние проекты.
- Для glTF/GLB и Assimp действуют ограничения движка (PBR-материалы, whitelist,
  `s3ocompat`, иерархия pieces/метафайлы) — см.
  [../file-formats/models.md](../file-formats/models.md).

## Связанные разделы

- [../file-formats/models.md](../file-formats/models.md),
  [../file-formats/maps.md](../file-formats/maps.md)
- [../models/index.md](../models/index.md),
  [../maps/map-creation.md](../maps/map-creation.md)
- [../troubleshooting/model-not-loading.md](../troubleshooting/model-not-loading.md),
  [../troubleshooting/invalid-s3o.md](../troubleshooting/invalid-s3o.md)

## Источники

`doc/site/content/docs/guides/tools.md`, `rts/Rendering/Models/IModelParser.cpp`,
`rts/Rendering/Models/GLTFParser.cpp`, `rts/Rendering/Models/AssParser.cpp`,
`rts/Map/Generation/BlankMapGenerator.cpp`, `tools/scripts/obj2lua.lua`,
`doc/site/content/changelogs/changelog-2025-06.markdown`,
`doc/site/content/changelogs/changelog-2026-07.markdown`,
`doc/pr-changelogs/3506.md`.
