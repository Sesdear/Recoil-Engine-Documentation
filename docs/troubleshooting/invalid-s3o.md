# Ошибка S3O («corrupted header/piece» или модель не читается)

Симптомы: `[S3OParser] corrupted header for model-file ...`,
`[S3OParser] corrupted piece for model-file ...`, `[FATAL ERROR]: could not
load model ...`, модель не отображается/не открывается в сторонних
инструментах. Страница объясняет, как проверить `.s3o` в Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) и какие
ошибки типичны. Структура и проверки подтверждены по pinned-исходникам
(`VERIFIED_SOURCE`); реальные файлы в этом окружении не проверялись
(`PARTIAL`).

## Быстрая проверка

1. **Размер файла.** Он должен быть не меньше `sizeof(S3OHeader)` и содержать
   все pieces по смещениям `rootPiece`/`children`; обрезанный файл — самая
   частая причина `corrupted header/piece`.
2. **Смещения.** Все смещения (`name`, `vertices`, `vertexTable`, `children`,
   `rootPiece`, `texture1`, `texture2`) отсчитываются от начала файла (не от
   piece!). Проверьте, что они в пределах размера файла и указывают на
   корректные данные.
3. **Endianness.** Формат little-endian; на little-endian платформах `swap()`
   ничего не делает, на big-endian — меняет порядок. Не редактируйте файл как
   big-endian на x86.
4. **Имя и версия.** Ожидается `"Spring unit\0"` (12 байт) и версия `0`.
   Парсер не проверяет magic, но инструменты/экспортеры могут.
5. **Число pieces.** Не более 65534; для производительности избегайте сотен
   pieces в одной модели.
6. **Текстуры.** `texture1`/`texture2` — смещения к null-terminated строкам
   (или 0). Отсутствие файла текстуры — не ошибка парсера (warning и dummy),
   но может выглядеть как чёрная/однотонная модель; см. [black-textures.md](black-textures.md).
7. **Пустые piece.** Если после `Trianglize` индексы пусты (неверный
   `primitiveType`/`vertexTableSize`), piece останется без геометрии.

## Как проверить файл

- Откройте модель в S3O-совместимом редакторе/аддоне (Blender + S3O Kit,
  Upspring; см. [../tools/model-and-map-editors.md](../tools/model-and-map-editors.md),
  [../models/s3o-tools.md](../models/s3o-tools.md)) и пересохраните.
- Сравните размер файла с ожидаемым по заголовку/смещениям; проверьте
  hex-просмотр начала файла (`magic`, `version`, `rootPiece`).
- Для автоматической проверки смещений можно написать простой парсер по
  структурам `s3o.h` (аналогично примеру для `.sdfz` в
  [../file-formats/replays.md](../file-formats/replays.md)); готового CLI-
  валидатора в репозитории не найдено (`PARTIAL`).
- Включите `LogSections=Model,Piece,VFS`; точную причину ищите в
  `[FATAL ERROR]: could not load model ... (reason: [S3OParser] ...)`.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| `corrupted header for model-file` | Файл меньше заголовка/повреждён | Переэкспортируйте модель; проверьте размер файла |
| `corrupted piece for model-file` | `offset + sizeof(Piece) > fileBuf.size()` или битое смещение | Проверьте смещения от начала файла; пересохраните в редакторе |
| Модель не открывается в инструменте | Неверный magic/версия или hand-edit | Ожидается `"Spring unit\0"` и `version = 0`; не правьте бинарник вручную |
| Piece существует, но пуст/не виден | После `Trianglize` индексы пусты (неверный `primitiveType`/`vertexTableSize`) | Проверьте геометрию/примитивы при экспорте |
| Нулевые/NaN нормали | Нормали заменяются на `ZeroVector`, освещение некорректно | Пересчитайте нормали в редакторе |
| Модель чёрная/без текстуры | Отсутствует текстура (warning) или неверные `tex1`/`tex2` | См. [black-textures.md](black-textures.md); проверьте смещения строк текстур |
| `could not load model` с `reason: ...` | Любая из ошибок парсера S3O | Смотрите `reason` и секции `Model`/`Piece` |
| Слишком много pieces | > 65534 (лимит) | Упростите модель; лимит `MAX_PIECES_PER_MODEL` |

??? note "Внутреннее устройство движка (C++)"
    Структуры из [`s3o.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h):

    ### `S3OHeader`

    | Поле | Тип | Смысл |
    |---|---|---|
    | `magic[12]` | char | Ожидается `"Spring unit\0"` (парсер `CS3OParser::Load` magic **не проверяет**, но формат подразумевает его) |
    | `version` | int | `0` |
    | `radius`, `height` | float | Радиус/высота модели; если `<= 0.01`, вычисляются по геометрии |
    | `midx`, `midy`, `midz` | float | Смещение центра (relMidPos) |
    | `rootPiece` | int | Файловое смещение корневого `Piece` |
    | `collisionData` | int | Должно быть `0` (collision-данные не поддерживаются) |
    | `texture1`, `texture2` | int | Файловые смещения к строкам имён текстур (или `0`) |

    ### `Piece`

    Поля: offsets/ids (`name`, `numchildren`, `children`, `numVertices`,
    `vertices`, `vertexType`, `primitiveType`, `vertexTableSize`, `vertexTable`,
    `collisionData`) и смещение от родителя `xoffset/yoffset/zoffset`.
    `primitiveType`: `0` triangles, `1` triangle strips, `2` quads. Индексы
    вершин — 32-битные; для strip `0xffffffff` — маркер конца strip.

    `CS3OParser::LoadPiece`:

    - проверяет `offset + sizeof(Piece) <= fileBuf.size()`; иначе
      `content_error("[S3OParser] corrupted piece for model-file ...")`;
    - читает имя как C-строку по смещению `fp->name` (без проверки границы в
      этом месте — потенциально опасно для ручных правок);
    - рекурсивно читает дочерние pieces; модель > `MAX_PIECES_PER_MODEL`
      (65534) отклоняется;
    - `Trianglize`: если strip имеет < 3 индексов или quad-индексы не кратны
      4 — геометрия очищается и примитив становится `TRIANGLES` (piece будет
      пустым); strip с маркерами `-1`/`-1U` корректно обрабатывается;
    - нормали с нулевой/NaN длиной заменяются на `ZeroVector` (освещение может
      выглядеть некорректно);
    - тангенты вычисляются автоматически `SetVertexTangents`.

    Источник: [`S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L39-L259).

## Ограничения

- Парсер не выполняет полную валидацию всех смещений/строк; некоторые битые
  файлы могут привести к неопределённому поведению/падению, а не к
  `content_error`. Проверяйте файлы в редакторе/на копии.
- Готового CLI-валидатора S3O в репозитории нет (`PARTIAL`).
- Документация формата S3O и инструменты — в
  [../models/s3o-spec.md](../models/s3o-spec.md),
  [../models/s3o-editor-guide.md](../models/s3o-editor-guide.md).

## Связанные разделы

- [model-not-loading.md](model-not-loading.md), [black-textures.md](black-textures.md),
  [missing-model-pieces.md](missing-model-pieces.md)
- [../file-formats/models.md](../file-formats/models.md)
- [../models/s3o-spec.md](../models/s3o-spec.md)
- [../tools/model-and-map-editors.md](../tools/model-and-map-editors.md)

??? info "Источники и проверка достоверности"
    - `rts/Rendering/Models/s3o.h`, `rts/Rendering/Models/S3OParser.cpp`,
      `rts/Rendering/Models/IModelParser.cpp`.
    - Структуры и проверки подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); практическая проверка файлов не выполнялась
      (`PARTIAL`).

## Следующий шаг

Если модель загрузилась, но часть pieces отсутствует или не анимируется,
смотрите [missing-model-pieces.md](missing-model-pieces.md).
