# Модели: поддерживаемые форматы и загрузка

Сводка по `CModelLoader` и парсерам моделей Recoil Engine `2026.11.11`:
какие расширения поддерживаются, как ищется файл, что читается из метаданных
и какие ошибки/лимиты действуют. Подробные руководства и спецификации — в
[../models/index.md](../models/index.md),
[../models/supported-formats.md](../models/supported-formats.md),
[../models/s3o-spec.md](../models/s3o-spec.md),
[../models/gltf.md](../models/gltf.md).

## Поддерживаемые форматы

`RegisterModelFormats` в
[`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L48-L90):

| Расширение | Парсер | Примечание | Статус |
|---|---|---|---|
| `.3do` | `C3DOParser` | Старый формат Total Annihilation | `VERIFIED_SOURCE` |
| `.s3o` | `CS3OParser` | Основной формат Recoil/Spring; см. `s3o.h` | `VERIFIED_SOURCE` |
| `.gltf`, `.glb` | `CGLTFParser` | fastgltf; добавлен в 2025.06 | `VERIFIED_SOURCE` |
| `.3ds`, `.dae`, `.lwo`, `.obj`, `.blend` | `CAssParser` | Assimp; только эти расширения из whitelist | `VERIFIED_SOURCE` |

## Поиск файла и кэширование

`CModelLoader::FindModelPath`: если расширение не задано, перебираются
парсеры в порядке выше и проверяется `name + "." + ext` в `SPRING_VFS_ZIP`;
затем путь ищется как есть, затем с префиксом `objects3d/`
([`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L180-L214)).
Модели кэшируются по полному имени и по имени без расширения; лимит
`MAX_MODEL_OBJECTS = 3840`
([`3DModelDefs.hpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9)).

## S3O и 3DO

- **S3O** (`rts/Rendering/Models/s3o.h`): заголовок `S3OHeader` (`magic`
  `"Spring unit\0"`, `version`, `radius`, `height`, `midx/midy/midz`,
  `rootPiece`, `collisionData`, offsets `texture1/texture2`), рекурсивные
  `Piece` с `xoffset/yoffset/zoffset`, вершины и индексы. Парсер проверяет
  размер файла/границы piece и приводит примитивы (triangles/strip/quads) к
  треугольникам; отсутствие файла/битый заголовок/битый piece дают
  `content_error`
  ([`S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L38-L165)).
- **3DO** (`3DOParser.cpp`): бинарный формат TA с 16-битными координатами
  (`SCALE_FACTOR_3DO = 1/65536`), палитровые текстуры, объекты/примитивы;
  текстуры ищутся через `C3DOTextureHandler`.
- **Текстуры S3O**: `CS3OTextureHandler` использует две текстуры: `tex1`
  (RGB + alpha как teamcolor) и `tex2` (glow/reflectivity/alpha); отсутствие
  `tex1` даёт warning и dummy-текстуру
  ([`S3OTextureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L110-L180)).
  Подробнее — [../textures/s3o-texture-handler.md](../textures/s3o-texture-handler.md).

## glTF/GLB и Assimp

- **glTF/GLB** (`GLTFParser.cpp`): поддерживаются `.gltf`/`.glb`, внешние
  буферы/изображения через VFS; парсер создаёт пустые root/sub-root pieces для
  иерархии. Из метаданных сцены (`extras`) и Lua-метафайла читаются `tex1`,
  `tex2`, `mins`, `maxs`, `midpos`, `height`, `radius`, `fliptextures`,
  `invertteamcolor`, `s3ocompat`
  ([`GLTFParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L292-L355),
  [`ModelUtils.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp#L300-L355)).
  Материалы/текстуры, встроенные в glTF (PBR-подход), и PBR-шейдер движком не
  используются; текстуры задаются через `tex1/tex2`/`unittextures/`
  (changelog 2025.06). Поддержка `COLOR_0` (vertex color, атрибут 15,
  `model.vertexColor`) и `COLOR_0`/`s3ocompat` — см.
  [`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L10-L12).
- **Assimp**: whitelist `3ds`, `dae`, `lwo`, `obj`, `blend`; метафайл
  `*.lua` (`<model>.lua`/`<path>.lua`) содержит таблицу с теми же полями
  (`tex1`, `tex2`, `mins`, `maxs`, `midpos`, `radius`, `height`,
  `fliptextures`, `invertteamcolor`, `s3ocompat`), а также может переопределять
  иерархию pieces (см. `AssParser.cpp`: `Loading pieces from root node`,
  `Found metadata for piece`, ошибки `invalid pieces hierarchy`)
  ([`AssParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L522-L640)).
- `s3ocompat = true` включает ту же right-handed ↔ left-handed конверсию, что
  и в S3O; в 2025.06 помечено как экспериментальное/«probably very bugged», а в
  2026.09 для GLTF/GLB с `s3ocompat = true` изменена ориентация анимаций
  (Y/Z swapped) — проверяйте модели после обновления
  ([`changelog-2025-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L138-L146),
  [`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L10-L12)).

## Практическая реализация

- Для нового проекта используйте `.s3o` (основной формат) или `.gltf`/`.glb`;
  `.3do` — для совместимости со старыми ассетами TA.
- Указывайте файл модели в `UnitDef` (`objectName`/`objectname`) относительно
  VFS; если расширение не указано, движок переберёт парсеры и добавит
  `objects3d/`.
- Текстуры S3O кладите в `unittextures/` (или путь из `tex1`/`tex2`);
  отсутствие `tex1` даёт dummy-текстуру и warning.
- glTF/GLB: задавайте `tex1`/`tex2` через `extras` или Lua-метафайл;
  встроенные PBR-материалы не используются.
- Assimp: используйте только расширения из whitelist и при необходимости
  Lua-метафайл для pieces/метаданных.
- Проверяйте `infolog.txt` с `LogSections=Model,Piece,VFS`.

## Типичные ошибки и лимиты

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `could not load model "<name>" (reason: ...)` и остановка загрузки игры | `ParseModel` ловит `content_error`, подставляет dummy и `LogErrors` затем выбрасывает `content_error` | Исправьте модель/путь по тексту reason; ищите в `infolog.txt` ([`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L250-L276), [`IModelParser.cpp:415-435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L415-L435)) |
| Модель не найдена | Неверный путь/расширение, файл не в VFS-архиве игры | Проверьте `objects3d/`, регистр и `LogSections=Model,Piece,VFS` |
| `A model has too many pieces...` | Превышен `MAX_PIECES_PER_MODEL = 65534` | Уменьшите число pieces; changelog предупреждает о низкой производительности моделей с сотнями pieces |
| Исчерпан пул моделей | Превышен `MAX_MODEL_OBJECTS = 3840` | Сократите число уникальных моделей |
| Предупреждение об отсутствующей `tex1` и dummy-текстура | У S3O/glTF не найдена первая текстура | Укажите корректный путь `tex1`/`tex2` или `unittextures/` |
| После обновления 2026.09 модель/анимация развёрнута иначе | Изменена ориентация анимаций у GLTF/GLB с `s3ocompat = true` | Проверьте `s3ocompat`/метаданные; при необходимости обновите конвертацию |
| Инструмент/шейдер ломается на VBO моделей | В 2026.09 `VBO:ModelsVBO()` элемент стал 80 байт (было 76) | Обновите шейдеры/инструменты, читающие VBO напрямую ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L11-L12)) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `CModelLoader` хранит зарегистрированные пары «расширение → парсер»
    (`RegisterModelFormats`), кэш моделей по полному имени и без расширения и
    массив `models` размера `MAX_MODEL_OBJECTS`. `ParseModel` создаёт
    `S3DModel`, вызывает парсер и при исключении `content_error` сохраняет
    ошибку в `errors`; `LogErrors` затем прерывает загрузку. Для S3O парсер
    проверяет границы piece и нормализует примитивы; для glTF/Assimp
    метаданные читаются из `extras`/Lua-метафайла через `ModelUtils`.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/Rendering/Models/IModelParser.cpp`,
    `S3OParser.cpp`, `3DOParser.cpp`, `GLTFParser.cpp`, `AssParser.cpp`,
    `ModelUtils.cpp`, `3DModelDefs.hpp`,
    `rts/Rendering/Textures/S3OTextureHandler.cpp`,
    `doc/site/content/changelogs/changelog-2025-06.markdown`,
    `doc/site/content/changelogs/changelog-2026-09.markdown`.
    Статусы форматов — `VERIFIED_SOURCE`.

## Связанные материалы

- [textures.md](textures.md), [index.md](index.md)
- [../models/index.md](../models/index.md), [../models/s3o-spec.md](../models/s3o-spec.md),
  [../models/gltf.md](../models/gltf.md)
- [../debugging/lua-errors.md](../debugging/lua-errors.md)
- [../troubleshooting/model-not-loading.md](../troubleshooting/model-not-loading.md)
