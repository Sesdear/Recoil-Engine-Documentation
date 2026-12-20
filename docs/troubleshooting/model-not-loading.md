# Модель не загружается

Симптомы: в `infolog.txt` ошибка загрузки модели, игра аварийно завершает
загрузку (с 2025.01 отсутствующая/битая модель — фатальная ошибка загрузки,
чтобы не возникало desync), либо в игре видна dummy-модель/ошибка парсера.
Страница описывает поиск модели и разбор ошибок в Recoil Engine **2026.11.11**
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Проверки сверены с
pinned-исходниками (`VERIFIED_SOURCE`); реальные модели в этом окружении не
проверялись (`PARTIAL`).

## Где движок ищет модель

`CModelLoader::FindModelPath`:

1. Если в имени нет расширения — перебирает парсеры в порядке регистрации:
   `3do`, `s3o`, `gltf`, `glb`, затем Assimp-расширения whitelist
   (`3ds`, `dae`, `lwo`, `obj`, `blend`), проверяя `name.<ext>` в
   `SPRING_VFS_ZIP` (архивы MOD/MAP/MENU/BASE, без loose RAW/PWD).
2. Затем проверяет `name` как есть.
3. Затем ищет в `objects3d/<name>`.

- Текстуры S3O ищутся по имени из модели, затем `"unittextures/" + имя`;
  отсутствие `tex1` — warning (не фатально), dummy-текстура.

## Типичные ошибки и причины

| Сообщение (пример) | Причина | Что делать |
|---|---|---|
| `[FATAL ERROR]: could not load model "<name>" (reason: ...)` | `ParseModel` поймал `content_error`: файл не найден, неизвестный формат, битый заголовок/piece, ошибка Assimp/glTF | Смотрите `reason` и секции `Model`/`Piece`; проверьте путь `objects3d/`, расширение, формат |
| `could not find a parser for model "..." (unknown format?)` | Расширение не входит в список парсеров (например, `.fbx`, `.stl`) | Пересохраните в `.s3o`, `.gltf/.glb` или разрешённый Assimp-формат ([../file-formats/models.md](../file-formats/models.md)) |
| `A model has too many pieces (>65534): ...` | Превышен `MAX_PIECES_PER_MODEL` | Уменьшите число pieces; см. [../models/model-pieces.md](../models/model-pieces.md) |
| `[S3OParser] could not find model-file ...` / `corrupted header` / `corrupted piece` | Нет файла или битый S3O | См. [invalid-s3o.md](invalid-s3o.md) |
| `[3DOParser] could not find model-file ...` / `failed to read model-file` | Нет/битый 3DO | Проверьте файл и путь |
| `Error loading GLTF file ...` / `invalid primitive type` | Битый/неподдерживаемый glTF | Проверьте валидность glTF 2.0, примитивы (только triangles), наличие внешних буферов в VFS |
| `[AssimpParser] Model Import: ...` / `invalid pieces hierarchy` | Assimp не смог импортировать или неверная иерархия/имена pieces | Проверьте меш-иерархию, метафайл `*.lua` (см. `AssParser.cpp`) |
| `[CModelLoader::GetCachedModel] Model pool of size 3840 is exhausted` | Загружено > `MAX_MODEL_OBJECTS` моделей | Сократите число уникальных моделей |
| `piece ... has N normals with invalid length` | Нулевые/битые нормали (DEBUG-сообщение `CheckPieceNormals`) | Почините нормали в редакторе/экспорте |
| `No meta-file '*.lua'` (info) | Для Assimp/glTF нет Lua-метафайла | Не фатально — используются значения по умолчанию/из модели; создайте метафайл при необходимости (`tex1`, `tex2`, `midpos`, ...) |

## Диагностика

1. **Включите подробные логи модели:**

   ```ini
   # springsettings.cfg
   LogSections = Model:20,Piece:20,VFS:30,ArchiveScanner:30
   LogFlushLevel = 40
   ```

2. **Проверьте, что файл реально лежит в VFS игры/зависимостей/base:**
   - `objects3d/<имя>.<ext>`; убедитесь, что архив/`.sdd` содержит его и
     VFS-режим `SPRING_VFS_ZIP` видит файл (архивы игры/карты/base; loose-файлы
     вне архивов могут быть не видны для этого пути).
   - Для `.sdd` проверьте регистр имён и путь.
3. **Для glTF/Assimp проверьте метафайл:** `<model>.lua`/`<path>.lua`
   (Lua-таблица); ошибки парсинга метафайла логируются на уровне INFO, а не
   всегда фатальны.
4. **Проверьте `PreloadModels`:** при `PreloadModels=1` (значение по умолчанию
   `true`) ошибки загрузки моделей попадают в `LogErrors` и приводят к
   `content_error` загрузки игры; игра не должна молча подменять модель
   dummy.
5. **Если проблема только с рендером** (модель загружена, но не видна/чёрная) —
   см. [black-textures.md](black-textures.md), [missing-model-pieces.md](missing-model-pieces.md),
   [wrong-pivots.md](wrong-pivots.md).

## Типичные ошибки диагностики

| Симптом | Причина | Решение |
|---|---|---|
| Файл лежит на диске, но движок его не видит | Файл вне data-dir/VFS или лежит в loose-каталоге, который не входит в `SPRING_VFS_ZIP` | Положите файл в архив игры/`.sdd` в `objects3d/`; проверьте путь/регистр |
| Ошибка «unknown format» для `.fbx`/`.stl` | Формат вне whitelist | Экспортируйте в поддерживаемый формат |
| Модель загрузилась в headless, но не рисуется в игре | Headless не проверяет рендер | Проверяйте визуал в обычном `spring` |
| `No meta-file` считают фатальной ошибкой | Это INFO-сообщение, значения берутся по умолчанию | Создайте `<model>.lua` только при необходимости переопределить `tex1`/`tex2`/`midpos` и т.п. |
| `Model pool of size 3840 is exhausted` | Слишком много уникальных моделей | Сократите число моделей/атласов |

??? note "Внутреннее устройство движка (C++)"
    - Поиск пути модели:
      [`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L180-L214).
    - Ошибки парсинга/метафайлов:
      [`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L250-L276),
      [`IModelParser.cpp:415-435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L415-L435),
      [`AssParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L522-L640),
      [`GLTFParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L422-L458).
    - `PreloadModels`:
      [`WorldDrawer.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L56).

## Ограничения

- Конкретные ошибки Assimp/glTF зависят от файла; полный лог ошибки может
  быть на уровне ERROR/INFO без деталей — проверяйте метаданные и валидность
  файла в стороннем валидаторе.
- Успешная загрузка в headless не гарантирует корректную отрисовку.
- В этом окружении реальные модели не загружались (`PARTIAL`).

## Связанные разделы

- [../file-formats/models.md](../file-formats/models.md)
- [../models/index.md](../models/index.md),
  [../models/supported-formats.md](../models/supported-formats.md),
  [../models/s3o-spec.md](../models/s3o-spec.md), [../models/gltf.md](../models/gltf.md)
- [invalid-s3o.md](invalid-s3o.md), [black-textures.md](black-textures.md),
  [missing-model-pieces.md](missing-model-pieces.md)

??? info "Источники и проверка достоверности"
    - `rts/Rendering/Models/IModelParser.cpp`, `S3OParser.cpp`, `3DOParser.cpp`,
      `GLTFParser.cpp`, `AssParser.cpp`, `ModelUtils.cpp`, `3DModelDefs.hpp`,
      `rts/Rendering/WorldDrawer.cpp`.
    - Правила поиска и сообщения подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); реальные запуски не выполнялись (`PARTIAL`).

## Следующий шаг

Если ошибка указывает на повреждённый S3O, переходите к
[invalid-s3o.md](invalid-s3o.md).
