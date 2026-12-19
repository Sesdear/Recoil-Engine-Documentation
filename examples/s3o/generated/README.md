# Generated S3O examples

Эти файлы созданы скриптами из этой же папки и предназначены для примеров и ручной проверки:

| Файл | Команда генерации |
| --- | --- |
| `simple_cube.s3o`, `simple_cube_1.tga`, `simple_cube_2.tga` | `python3 examples/s3o/create_simple_s3o.py` |
| `hierarchy.s3o`, `hierarchy_1.tga`, `hierarchy_2.tga` | `python3 examples/s3o/hierarchy_example.py` |

- `simple_cube.s3o` — куб 16×16×16 elmo (Y-up, стоит на Y=0), 24 вершины, 36 индексов, UV 0..1 на каждой грани.
- `simple_cube_1.tga` — 64×64 BGRA TGA: RGB — диффуз, A — маска team color (полоса U∈[0.10, 0.25)).
- `simple_cube_2.tga` — 64×64 BGRA TGA: R — свечение, G — отражательность, A=255 (1-bit opacity cutoff).
- `hierarchy.s3o` — `base → turret → {barrel, antenna}`, демонстрация локальных смещений и DFS-порядка `pieceObjects`.

Проверка:

```bash
python3 tools/s3o/s3o_tool.py validate examples/s3o/generated/simple_cube.s3o
python3 tools/s3o/s3o_tool.py info examples/s3o/generated/hierarchy.s3o
python3 -m unittest tests.test_s3o -v
```

Чтобы проверить текстуры в движке, положите `.tga` и `.s3o` в `objects3d/` и `unittextures/` тестовой игры/мода и укажите модель в `UnitDef`.
