<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# Примеры и генераторы S3O

| Пример | Описание | Статус | Каталог |
|---|---|---|---|
| Примеры и генераторы S3O | Набор автономных Python-примеров для работы с форматом S3O через библиотеку tools/s3o/s3o.py и CLI tools/s3o/s3o_tool.py: | проверен тестами (VERIFIED_TEST); запуск в графическом движке не выполнялся | [`examples/s3o/`](https://github.com/Sesdear/Recoil-Engine-Documentation-/tree/main/examples/s3o/) |

## Примеры и генераторы S3O


Каталог: [`examples/s3o/`](https://github.com/Sesdear/Recoil-Engine-Documentation-/tree/main/examples/s3o/) · Статус: проверен тестами (VERIFIED_TEST); запуск в графическом движке не выполнялся


## Назначение

Набор автономных Python-примеров для работы с форматом S3O через
библиотеку [`tools/s3o/s3o.py`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/tools/s3o/s3o.py) и CLI
[`tools/s3o/s3o_tool.py`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/tools/s3o/s3o_tool.py):

- `create_simple_s3o.py` — генерирует минимальный корректный S3O-куб
  (24 вершины, 36 индексов, UV 0..1) и две TGA-текстуры (diffuse/team-color
  mask и emission/reflectivity/opacity cutoff);
- `hierarchy_example.py` — строит иерархию pieces `base → turret →
  {barrel, antenna}`, выводит DFS-порядок, локальные/мировые смещения и
  демонстрирует перепривязку (reparenting) с сохранением позиции;
- `convert_example.py` — конвертирует простое JSON-описание модели или
  подмножество Wavefront OBJ (`v`/`vt`/`vn`/`f`, группы `g`/`o`) в S3O;
  ограничения честно перечислены в docstring (без материалов, анимаций,
  вращений/масштабов и т. п.);
- `generated/` — готовые результаты примеров (`simple_cube.*`, `hierarchy.*`)
  и их описание в [`generated/README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/examples/s3o/generated/README.md).

## Требования

- Python 3.10+ (используется только стандартная библиотека);
- checkout репозитория документации с `tools/s3o/` (скрипты добавляют его в
  `sys.path` автоматически).

## Структура

```text
examples/s3o/
├── README.md
├── create_simple_s3o.py      # минимальный куб + две TGA-текстуры
├── hierarchy_example.py      # иерархия pieces и DFS-обход
├── convert_example.py        # JSON/OBJ → S3O (ограниченное подмножество)
└── generated/
    ├── README.md
    ├── simple_cube.s3o, simple_cube_1.tga, simple_cube_2.tga
    └── hierarchy.s3o, hierarchy_1.tga, hierarchy_2.tga
```

## Запуск

```bash
# Пересоздать simple_cube.* и hierarchy.* (из корня репозитория)
python3 examples/s3o/create_simple_s3o.py
python3 examples/s3o/hierarchy_example.py

# Конвертация собственного JSON/OBJ
python3 examples/s3o/convert_example.py model.obj /tmp/model.s3o --tex1 model_1.tga --tex2 model_2.tga

# Проверка результата
python3 tools/s3o/s3o_tool.py validate examples/s3o/generated/simple_cube.s3o
python3 tools/s3o/s3o_tool.py info examples/s3o/generated/hierarchy.s3o
python3 -m unittest tests.test_s3o -v
```

## Ожидаемый результат

- `create_simple_s3o.py` создаёт `simple_cube.s3o` и две TGA-текстуры в
  `generated/`; `s3o_tool.py validate` сообщает `errors=0` (ожидаемое
  предупреждение `no_texture2` для моделей без второй текстуры допустимо при
  явном указании текстур).
- `hierarchy_example.py` печатает дерево pieces в порядке DFS `base, turret,
  barrel, antenna` и смещения, соответствующие локальным трансляциям.
- `convert_example.py` сохраняет геометрию/UV/нормали поддерживаемого
  подмножества JSON/OBJ; неподдерживаемые элементы (материалы, сглаживание,
  анимации) не переносятся.

## Статус тестирования

- **`VERIFIED_TEST` для инструментов S3O**: `tests/test_s3o.py` (24 unittest)
  проходит, включая размеры структур, round-trip запись/чтение, UV/нормали,
  иерархию, TGA-заголовки и конвертацию; `s3o_tool.py validate --strict` на
  сгенерированных моделях возвращает `errors=0`.
- **В графическом движке модели не запускались**: визуальный рендер текстур,
  team-color маски и иерархии pieces в матче не проверялся (`PARTIAL`).
  Для проверки в игре положите `.s3o` в `objects3d/`, `.tga` в
  `unittextures/` и укажите модель в `UnitDef`.

