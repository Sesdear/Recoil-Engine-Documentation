# S3O-инструменты: Python, C++ читатель, примеры и тесты

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_TEST` — Python-тесты (`24` теста) и C++ читатель реально собраны и запущены; движковый рантайм не запускался.

Страница описывает автономный набор инструментов для чтения, записи, валидации и конвертации S3O. Он не зависит от сборки движка и сторонних Python-пакетов — удобен для проверки моделей до запуска игры и для генерации учебных ассетов.

## Быстрый старт

```bash
# краткая информация + дерево частей
python3 tools/s3o/s3o_tool.py info model.s3o

# машинно-читаемая информация
python3 tools/s3o/s3o_tool.py info model.s3o --json

# валидация (--strict считает предупреждения ошибкой)
python3 tools/s3o/s3o_tool.py validate model.s3o
python3 tools/s3o/s3o_tool.py validate model.s3o --strict --json

# канонизация/roundtrip
python3 tools/s3o/s3o_tool.py roundtrip in.s3o out.s3o

# конвертация JSON/OBJ в S3O
python3 tools/s3o/s3o_tool.py convert shape.obj out.s3o --format auto --tex1 my1.dds --tex2 my2.dds --scale 1.0
python3 tools/s3o/s3o_tool.py convert model.json out.s3o --midpos 0,8,0 --radius 0 --height 0
```

Коды возврата CLI: `0` — успех; `1` — ошибка парсинга/валидации/конвертации или (при `--strict`) предупреждения; `2` — ошибка аргументов CLI. `convert` отказывается записывать модель с validation errors.

Типичный результат проверки учебной модели `04-first-unit-model`:

```bash
python3 ../../../tools/s3o/s3o_tool.py info objects3d/model_unit.s3o
python3 ../../../tools/s3o/s3o_tool.py validate objects3d/model_unit.s3o
# Ожидается: pieces base (offset 0) и top (offset 0,10,0), errors=0,
# допустимое предупреждение no_texture2 (если texture2 не задана)
```

## Состав инструментов

| Путь | Назначение |
| --- | --- |
| `tools/s3o/s3o.py` | Python-библиотека: dataclasses, `read_s3o`/`write_s3o`, валидатор, иерархия, триангуляция, JSON/OBJ → S3O |
| `tools/s3o/s3o_tool.py` | CLI: `info`, `validate`, `roundtrip`, `convert` |
| `tools/s3o/s3o_reader.cpp` | Автономный C++20 читатель/валидатор без движка |
| `examples/s3o/create_simple_s3o.py` | Генерация минимального куба S3O + демо-текстур TGA с team-color маской |
| `examples/s3o/hierarchy_example.py` | Пример дерева частей, смещений, DFS-порядка и `reparent_piece` |
| `examples/s3o/convert_example.py` | Конвертация простого JSON или OBJ в S3O (с честными ограничениями) |
| `examples/s3o/generated/` | Маленькие сгенерированные примеры + `README.md` |
| `tests/test_s3o.py` | `unittest`-тесты инструментов, включая сборку C++ читателя |

## Python API (`tools/s3o/s3o.py`)

Импорт при запуске из корня репозитория:

```python
import sys
sys.path.insert(0, "tools/s3o")
import s3o
```

### Структуры данных

- `S3OHeader` — `version`, `radius`, `height`, `midx/midy/midz` (свойство `midpos`), `collision_data`; поля `root_piece`, `texture1`, `texture2` хранят прочитанные сырые смещения и не участвуют в сравнении.
- `S3OPiece` — `name`, `vertices: list[S3OVertex]`, `indices: list[int]` (`0xFFFFFFFF`/`-1` — маркер strip), `primitive_type`, `vertex_type`, `collision_data`, `xoffset/yoffset/zoffset` (свойство `offset`), `children`.
- `S3OVertex` — `xpos/ypos/zpos`, `xnormal/ynormal/znormal`, `texu/texv`; удобные свойства `pos`, `normal`, `uv`, конструктор `from_values([x,y,z,nx,ny,nz,u,v])`.
- `S3OModel` — `header`, `root`, `texture1`, `texture2`; методы `pieces()` (DFS pre-order как `FlattenPieceTree`), `piece_map()`, `find_piece(name)`, `bounds()`, `calc_draw_radius()`, `calc_draw_height()`, `effective_radius()`, `effective_height()`.

Константы соответствуют [3DModelDefs.hpp:6-9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9) (`MAX_MODEL_OBJECTS = 3840`, `MAX_PIECES_PER_MODEL = 65534`) и [S3OParser.cpp:93-94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L93-L94) (`INITIAL_PIECE_POOL_SIZE = MAX_MODEL_OBJECTS * AVG_MODEL_PIECES = 61440`).

### Чтение и запись

```python
model = s3o.read_s3o("examples/s3o/generated/simple_cube.s3o")
raw = s3o.write_s3o_bytes(model)          # канонический детерминированный layout
s3o.write_s3o(model, "copy.s3o")          # или запись в файл
parsed = s3o.read_s3o_bytes(raw)
assert parsed == model
assert s3o.roundtrip_bytes(raw) == raw    # для канонического файла byte-identical
```

- `read_s3o(source, *, max_pieces=65534, check_magic=True)` принимает путь или `bytes`; `read_s3o_bytes(...)` — только байты.
- Ридер структурно строгий: проверяет границы header/piece/таблиц/строк, отрицательные счётчики, циклы и повторные ссылки на один `Piece`, лимит pieces. При повреждении выбрасывает `S3OParseError`.
- `write_s3o_bytes()` создаёт канонический layout: `header (52) | piece structs | child tables | vertices | indices | NUL-строки (выравнивание 4)`. Одинаковая модель всегда даёт одинаковые байты. Это **не** побайтовое сохранение произвольного «чужого» layout: старые смещения пересчитываются, семантика сохраняется.
- Строки кодируются UTF-8 с `surrogateescape` (обратимые произвольные байты), NUL внутри строк запрещён.

### Валидатор

`validate_s3o(model, *, strict=False) -> ValidationReport`; `report.ok` — нет ошибок, `report.errors`, `report.warnings`, `report.issues` (`Issue(severity, code, message, piece)`).

| Код | Уровень | Когда |
| --- | --- | --- |
| `bad_magic` | error | magic не `Spring unit\0` (при `check_magic=False` в ридере) |
| `version` | warning | `version != 0` (движок игнорирует) |
| `collision_data`, `piece_collision_data` | error | `collisionData != 0` |
| `header_nonfinite`, `nonfinite_offset`, `nonfinite_position`, `nonfinite_uv` | error | NaN/Inf |
| `radius_fallback`, `height_fallback` | info | `<= 0.01`, движок посчитает по bounds |
| `no_texture1`, `no_texture2` | warning | пустые имена текстур |
| `too_many_pieces` | error | `> 65534` |
| `piece_pool` | warning | `> 61440` (начальный пул движка) |
| `empty_name`, `duplicate_name`, `long_name` | warning/info | имена частей |
| `vertex_type` | warning | `vertexType != 0` |
| `unknown_primitive` | warning | `primitiveType` не 0/1/2 |
| `triangle_count`, `quad_count` | error | длина индексов не кратна 3/4 |
| `strip_marker`, `quad_marker` | error | `0xFFFFFFFF` не в strip |
| `strip_too_short`, `strip_engine_bug` | warning | strips: <3 индексов / дефект `Trianglize` 2026.11.11 |
| `index_range`, `indices_without_vertices` | error | индекс вне диапазона / индексы без вершин |
| `no_geometry` | info | часть без индексов (допустимый пустой/pivot piece) |
| `bad_normals` | warning | NaN/Inf/нулевые или не единичные нормали (движок логирует `<0.5`) |

Пример на реальном ассете движка `cont/base/springcontent/objects3d/fir_tree_large.s3o`: ридер и C++ читатель разбирают файл, валидатор сообщает `bad_normals` (464 из 496 нормалей не единичные/нулевые — особенность ассета, не ошибка парсинга).

### Иерархия и триангуляция

```python
offsets = s3o.global_offsets(model)       # id(piece) -> (x,y,z) в model space
tree_map = s3o.piece_map(model)           # name -> индекс в flattened pieces()
s3o.reparent_piece(model, child, new_parent)  # сохраняет model-space translation

tris = s3o.triangulate_indices(indices, s3o.PRIM_QUADS)
tris_correct = s3o.triangulate_indices(strip_indices, s3o.PRIM_TRIANGLE_STRIP)
tris_engine_bug = s3o.triangulate_indices(strip_indices, s3o.PRIM_TRIANGLE_STRIP, engine_compat=True)
```

`reparent_piece` проверяет self/descendant/root и пересчитывает локальное смещение как `child_global - new_parent_global`. `triangulate_indices` по умолчанию возвращает корректные треугольники (quads: `(a,b,c),(a,c,d)`; strips: чередование winding и разбиение по `0xFFFFFFFF`); `engine_compat=True` воспроизводит дефект `S3OParser.cpp:203-225` для тестов и диагностики.

### JSON/OBJ → S3O

`model_from_dict(data)`, `model_to_dict(model)`, `model_from_json(path)` и `obj_to_model(text, scale=1.0, texture1="", texture2="")`:

- JSON-схема: `texture1`, `texture2`, `version`, `radius`, `height`, `midpos: [x,y,z]`, `pieces: [...]` (одна корневая часть) или плоские `vertices`/`indices`/`name`; вершина — 8 чисел `[x,y,z,nx,ny,nz,u,v]` или объект с ключами.
- OBJ: `v`, `vt`, `vn`, `f` (включая отрицательные индексы и формы `v/vt/vn`, `v//vn`), `g`/`o` как отдельные части под пустым корнем. Полигоны триангулируются fan-ом. Без `vn` считается плоская нормаль треугольника.
- **Ограничения OBJ-конвертера:** нет материалов/встроенных текстур/сглаживающих групп кроме авторских нормалей, линий, кривых, анимаций, встроенных трансформаций; координаты не конвертируются (предполагается Y-up); winding не переворачивается.

## C++ читатель (`tools/s3o/s3o_reader.cpp`)

Требования: компилятор C++20, стандартная библиотека; движковых заголовков и внешних библиотек не требуется. Читает little-endian переносимо (`bit_cast`, без unaligned `reinterpret_cast`), проверяет границы, строки, циклы/повторы, лимит pieces и печатает сводку/валидацию.

```bash
g++ -std=c++20 -O2 -Wall -Wextra tools/s3o/s3o_reader.cpp -o /tmp/opencode/s3o_reader
/tmp/opencode/s3o_reader examples/s3o/generated/simple_cube.s3o --dump
/tmp/opencode/s3o_reader examples/s3o/generated/hierarchy.s3o --strict
/tmp/opencode/s3o_reader /tmp/opencode/RecoilEngine/cont/base/springcontent/objects3d/fir_tree_large.s3o
```

Флаги: `--dump` — печать дерева pieces, `--strict` — ненулевой код возврата при предупреждениях, `--quiet` — без вывода, только код возврата. При ошибке парсинга печатает `PARSE ERROR: ...` и возвращает `1`.

Фактическая проверка: сборка с `-Wall -Wextra` прошла без предупреждений; читатель успешно разобрал `examples/s3o/generated/simple_cube.s3o`, `hierarchy.s3o` и `fir_tree_large.s3o`; на файле `b"broken"` вернул ненулевой код.

## Примеры

### 1. Минимальный куб с team color

```bash
python3 examples/s3o/create_simple_s3o.py
# → examples/s3o/generated/simple_cube.s3o, simple_cube_1.tga, simple_cube_2.tga
```

Куб 16×16×16 elmo стоит на земле (`Y=0`), 24 вершины (по 4 на грань), 36 индексов, UV каждой грани `(0,0)..(1,1)`. В демо-текстурах:

- `simple_cube_1.tga` (64×64 BGRA TGA): диффузный цвет + альфа-маска team color (полоса `U ∈ [0.10, 0.25)` имеет A=255, остальное A=0);
- `simple_cube_2.tga`: R=0 (glow), G=64 (reflectivity ≈0.25), A=255 (1-bit opacity ≥0.5).

Скопируйте `.s3o` в `objects3d/`, `.tga` в `unittextures/` тестовой игры и укажите `objectname = "simple_cube";` в `UnitDef`. Это **не проверялось в рантайме движка** — только структурно/валидатором; визуальный результат зависит от загрузки TGA и winding.

### 2. Иерархия

```bash
python3 examples/s3o/hierarchy_example.py
```

Строит `base → turret → {barrel, antenna}`; `antenna` сначала создаётся у `base`, затем переносится под `turret` с сохранением глобальной позиции: `local = (6, 4, 0)` у `base` → после `reparent_piece` глобальная точка `(6, 4, 0)` сохраняется, локальное смещение становится `(6, 0, 0)` относительно `turret` (`turret` имеет offset `(0,4,0)`). Печатает flattened-порядок, `piece_map`, bounds, effective radius/height.

### 3. Конвертация OBJ/JSON

```bash
python3 examples/s3o/convert_example.py model.obj model.s3o --tex1 t1.dds --tex2 t2.dds --scale 1.0
python3 examples/s3o/convert_example.py model.json model.s3o
```

## Тесты

```bash
python3 -m unittest tests.test_s3o -v
# или discovery из корня:
python3 -m unittest discover -s tests -p 'test_s3o.py' -v
```

Что покрыто (`tests/test_s3o.py`, 24 теста):

- размеры структур, offsets header/piece/vertex, canonical roundtrip и byte-identical запись;
- пустые pieces/текстуры, Unicode/surrogateescape имена, fallback radius/height;
- иерархия, DFS-порядок, `reparent_piece` (сохранение позиции и отказ для некорректных случаев);
- primitive types: triangles, quads, strips с `0xFFFFFFFF`, корректная триангуляция и `engine_compat`;
- валидатор (ошибки/предупреждения/инфо), все основные коды;
- повреждённые файлы: обрезанный header, неверный magic, отрицательные/запредельные смещения и счётчики, незавершённые строки, циклы и разделяемые pieces, лимит pieces;
- JSON/OBJ конвертация, CLI (`info --json`, `validate`, `roundtrip`, `convert`, ошибка на повреждённом файле), запуск всех трёх example-скриптов;
- опциональная компиляция и запуск `s3o_reader.cpp` через `g++` (тест пропускается, если `g++` отсутствует).

Результат последнего запуска в этом окружении: `Ran 24 tests ... OK`; отдельных тестовых S3O-бинарников в `tests/` нет — файлы генерируются во временных каталогах. В `examples/s3o/generated/` лежат только маленькие примеры (куб ~1 КБ, иерархия ~4 КБ, TGA) с `README.md`.

## Ограничения инструментов

- Инструменты проверяют бинарную структуру и семантику формата, но не заменяют запуск движка: они не проверяют рендеринг, освещение, UV-ориентацию конкретных текстур, коллизии и Lua-скрипты.
- Валидатор не является официальным валидатором движка; его строгость выше, чем у `CS3OParser` (который не проверяет magic/version/collisionData и многие границы).
- OBJ/JSON-конвертер намеренно ограничен; для полноценного пайплайна используйте Blender → glTF/GLB (см. [blender-workflow.md](blender-workflow.md)) или собственный экспортёр.
- Roundtrip канонизирует layout и не сохраняет оригинальные «дыры»/порядок секций произвольного S3O-файла; семантика и валидность сохраняются.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `validate --strict` возвращает 1 | Есть предупреждения (например, `no_texture2` или `version`) | Посмотреть `--json`, исправить или осознанно принять предупреждение |
| `S3OParseError` на «рабочей» модели | Повреждены смещения/строки или нет NUL | Прогнать `info`/`validate`, найти код ошибки; пересобрать модель |
| `strip_engine_bug` | В модели `primitiveType = 1` | Перевести в треугольники (`primitiveType = 0`) |
| Модель прошла валидатор, но в игре не видна | Валидатор не проверяет winding, UV-ориентацию и текстуры | Проверить в игре; см. [s3o-spec.md](s3o-spec.md) и [textures/index.md](../textures/index.md) |
| `convert` не пишет файл | Validation errors в исходных данных | Исправить данные или убрать `--strict`-конфликтующие предупреждения |
| C++ читатель не собирается | Нет компилятора C++20 | Использовать Python-версию `s3o_tool.py` |

## Связанные материалы

- [Спецификация S3O](s3o-spec.md)
- [Руководство по редактору S3O](s3o-editor-guide.md)
- [Форматы моделей](supported-formats.md)
- [Модели и пайплайн](index.md)
- [Проект 04: модель юнита](../projects/04-first-unit-model.md)

## Следующий шаг

Если планируете собственный редактор S3O, изучите [руководство по редактору](s3o-editor-guide.md).

??? info "Источники и проверка достоверности"
    - Инструменты и примеры: `tools/s3o/s3o.py`, `tools/s3o/s3o_tool.py`, `tools/s3o/s3o_reader.cpp`, `examples/s3o/*`, `tests/test_s3o.py`.
    - Сверка констант с движком: [3DModelDefs.hpp:6-9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9), [S3OParser.cpp:93-94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L93-L94), [S3OParser.cpp:203-225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L203-L225).
    - Статус `VERIFIED_TEST`: Python-тесты (`24` теста) и C++ читатель реально собраны и запущены; движковый рантайм не запускался.
