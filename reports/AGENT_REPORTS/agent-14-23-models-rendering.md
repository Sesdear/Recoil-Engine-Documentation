# Agent 14–15/23: модели, S3O, текстуры, рендеринг, шейдеры

**Статус:** completed (2026-12-19)

## Созданные файлы

- Модели/S3O/текстуры/материалы: `docs/models/**` (8), `docs/textures/**` (8),
  `docs/materials/index.md`.
- Рендеринг и шейдеры: `docs/rendering/**` (11), `docs/shaders/**` (3).
- Инструменты: `tools/s3o/s3o.py`, `tools/s3o/s3o_tool.py`,
  `tools/s3o/s3o_reader.cpp`.
- Примеры: `examples/s3o/create_simple_s3o.py`, `hierarchy_example.py`,
  `convert_example.py`, `generated/*`.
- Тесты: `tests/test_s3o.py` (24 теста).

## Проверки

- `python3 -m unittest discover -s tests -p 'test_s3o.py'` — 24 теста, OK.
- `s3o_reader.cpp` собран `g++ -std=c++20 -O2 -Wall -Wextra` без
  предупреждений и проверен на сгенерированных моделях и реальном ассете
  `fir_tree_large.s3o`.
- `s3o_tool.py validate --strict` для сгенерированных примеров — `errors=0`.
- 20 Lua-блоков документации прошли `luac -p`; локальные ссылки/якоря и
  pinned-ссылки в разделах проверены.

## Ключевые уточнения и ограничения

- Зафиксированы расхождения cut-документации: `SetCameraState`,
  `SetGroundDecalTexture`, `gl.GetQueryCounter` → `gl.QueryCounter`,
  `ModelUniformData`/SSBO, legacy-путь Lua-материалов, `SetWaterParams`.
- Визуальные примеры шейдеров, Lua-материалов, VBO/VAO и декалей не
  запускались в графическом движке (`PARTIAL`/`UNVERIFIED`); S3O-инструменты
  проверены реально (`VERIFIED_TEST`).
