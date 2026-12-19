# Сценарий: сложные модели (`complex-models`)

**Назначение:** оценить влияние геометрии моделей (pieces, вершины, материалы,
текстуры) на загрузку, память и рендер.

**Статус:** шаблон; запусков не было (`PARTIAL`).

## Что проверяется

- Время предзагрузки/загрузки моделей и размер VBO (`S3DModelVAO`).
- GPU/CPU-стоимость отрисовки при разном числе pieces/вершин.
- Влияние текстур (формат/размер/mipmaps/альфа) и атласов.
- Поведение при `PreloadModels=1` и `Cache`/Tracy memory plots.

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| Модели | low-poly vs high-poly (одинаковое число юнитов) | один фактор за раз |
| `bench_unit` | юнит с тестируемой моделью | def-ы игры |
| `bench_count` | 50 / 200 / 500 | масштабирование |
| `bench_order` | `none` | исключить движение |
| `PreloadModels` | 1 (default) / 0 | config |
| `LoadingMT` | 0 (не включать в базовые серии) | экспериментально, может ломать стабильность |
| `Shadows` | 0 / 2 | тени добавляют проходы отрисовки |
| Камера | фиксированный обзор/дистанция | сопоставимость |

Лимиты: `MAX_MODEL_OBJECTS = 3840`, `MAX_PIECES_PER_MODEL = 65534`
([`3DModelDefs.hpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9)).
Подробности форматов — [../../docs/file-formats/models.md](../../docs/file-formats/models.md).

## Как запускать

- Две тестовые копии игры с разными моделями одного юнита (или разные юниты с
  одинаковыми характеристиками и разной геометрией).
- Серии через runner (`--order none`, одинаковый `bench_count`); для загрузки —
  короткие прогоны с логированием времени загрузки.

## Что измерять

| Метрика | Инструмент |
|---|---|
| Время загрузки/предзагрузки моделей | `infolog.txt` (`LogSections=Model,Piece,VFS`), таймеры |
| Размер модели (pieces/вершины), VBO | логи модели/`VBO:ModelsVBO()` (Lua API, если используется) |
| FPS/draw frame time, GPU-зоны | Tracy, внешний монитор, `Update(dt)` |
| RAM/VRAM | внешний монитор, Tracy `VRAM:*` |
| Ошибки моделей/текстур | `infolog.txt` (`[FATAL ERROR]: could not load model`) |

## Как фиксировать

- Одинаковые текстуры/настройки/камера/разрешение; описывайте модели
  (формат S3O/3DO/glTF/Assimp, число pieces, вершин, размер текстур).
- Проверяйте, что модели успешно загружены, а не заменены dummy-моделью
  (`Model`/`Piece` log sections; см.
  [../../docs/troubleshooting/model-not-loading.md](../../docs/troubleshooting/model-not-loading.md)).
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- Стоимость зависит от шейдера, батчинга, материала и драйвера; одни лишь
  треугольники не описывают нагрузку.
- В headless рендер моделей не выполняется; модель всё равно может
  загружаться для симуляции (collision volume/radius), проверяйте логи.

## Связанные разделы

- [../../docs/file-formats/models.md](../../docs/file-formats/models.md),
  [../../docs/file-formats/textures.md](../../docs/file-formats/textures.md)
- [../../docs/performance/level1-content.md](../../docs/performance/level1-content.md)
- [static-units.md](static-units.md)
