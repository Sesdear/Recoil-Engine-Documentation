# Чёрные, невидимые или неправильные текстуры

Симптомы: модель отображается чёрной/белой/розовой/без текстуры, текстура
перевёрнута, не видна альфа/teamcolor, ошибки загрузки изображений. Страница
разбирает проверенные причины в Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): поиск текстур, декодирование,
каналы S3O, DDS и шейдеры. Факты подтверждены по pinned-исходникам
(`VERIFIED_SOURCE`); визуальные запуски в этом окружении не выполнялись
(`PARTIAL`).

## Проверенные причины

### 1. Текстура не найдена

`CS3OTextureHandler::LoadAndCacheTexture` ищет файл:

1. по имени `model->texs[texNum]` через `CBitmap::Load(textureName)`;
2. если не вышло — `"unittextures/" + textureName`.

При отсутствии `tex1` пишется warning
`[LoadAndCacheTexture] could not load primary texture "<name>" from model
"<model>"`, и создаётся dummy-битмап (`SColor(255, 0, 0, ...)`); для `tex2`
dummy тоже создаётся без warning. Это может выглядеть как однотонная/чёрная
модель.

### 2. Файл не декодируется (`CBitmap::Load`)

- Для не-DDS файлов используется DevIL (`ilLoadL(IL_TYPE_UNKNOWN)`); при
  ошибке: `[BMP::Load] invalid bitmap "<file>" (loaded=...)` и dummy-битмап
  ([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1290-L1410)).
- Неподдерживаемый формат/палитра/битый файл — проверьте формат: DDS, PNG,
  JPG, TGA, BMP, TIF, HDR и т.д. (см. [../file-formats/textures.md](../file-formats/textures.md)).
- В **headless** DDS не декодируется: создаётся dummy-битмап 1×1 — не
  используйте headless для проверки текстур.

### 3. S3O-текстуры: каналы и порядок

- `tex1` — RGB (диффуз) + **альфа как teamcolor**;
- `tex2` — R=glow, G=reflectivity, A=альфа (1-bit/alpha); для `tex2`
  `invertAlpha` никогда не применяется.

Неправильный порядок `tex1`/`tex2` в S3O или отсутствие альфа-канала дают
неверный цвет/чёрный вид. См. [../textures/s3o-texture-handler.md](../textures/s3o-texture-handler.md),
[../textures/team-color.md](../textures/team-color.md).

### 4. DDS: переворот и формат

- Для `.dds` `flipDDS = (filename.find("unitpics") == npos)`: текстуры, кроме
  путей `unitpics`, переворачиваются по вертикали; для `unitpics` — нет
  ([`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1228-L1240)).
  Неправильная ориентация — частая причина «перевёрнутой» текстуры.
- Поддерживаемые DDS: DXT1/3/5, BC4/BC5/BC7, RGB/RGBA, half-float; BC7 не
  переворачивается при загрузке (PR 3826 пишет info). Неподдерживаемый
  формат/битый DDS → `ddsimage.load` возвращает false и `CBitmap::Load`
  завершается с false (без dummy в ветке DDS — дальнейшая обработка вернёт
  ошибку/пустую текстуру).

### 5. Цвет, нормали и шейдеры

- Цвет шрифтов/текстур зависит от GL state и шейдеров; с 2025.01 рендер
  шрифтов подчиняется GL color state (см.
  [../migration/from-spring.md](../migration/from-spring.md)).
- Тёмная текстура/модель может быть следствием отсутствия/неправильных
  нормалей (нулевые нормали → `ZeroVector`, `CheckPieceNormals` пишет
  DEBUG-сообщение) — проверьте нормали в модели.
- Для glTF/GLB встроенные материалы/текстуры не используются; `tex1`/`tex2`
  задаются через `*.lua` метафайл/`extras` и путь `unittextures/`. См.
  [../file-formats/models.md](../file-formats/models.md).

## Диагностика

```ini
# springsettings.cfg
LogSections = Texture:20,Model:20,Piece:20,VFS:30
LogFlushLevel = 40
```

- Ищите `[BMP::Load] invalid bitmap`, `[S3OTextureHandler] could not load
  primary texture`, `failed to load`.
- Проверьте, что файл лежит в VFS игры/зависимостей (`unittextures/` или
  путь из модели), а не только на диске вне data-dir; проверьте режим
  VFS/регистр.
- Запустите обычный `spring` (не headless) и сделайте дамп атласов
  `--textureatlas` (пишет `textureatlasN.tga`) для проверки содержимого
  атласов (`VERIFIED_SOURCE` флаг/код; реально не запускалось).
- Проверьте в редакторе/просмотрщике, что каналы `tex1`/`tex2` и альфа
  соответствуют ожиданиям; для S3O-модели — что в заголовке указаны верные
  смещения строк текстур.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Модель однотонная/чёрная | Текстура не найдена (`tex1`/`tex2`), создан dummy-битмап | Проверьте путь/имя в модели и `unittextures/`, включите `LogSections=Texture:20,VFS:30` |
| В логе `[BMP::Load] invalid bitmap` | Битый/неподдерживаемый файл или палитровое изображение | Пересохраните в поддерживаемый формат (PNG/DDS/DXT и т.п.) |
| Текстура чёрная только в `spring-headless` | Headless не декодирует DDS (dummy 1×1) | Проверяйте текстуры в обычном `spring` |
| Не видна teamcolor/альфа | Альфа `tex1` не задана или перепутаны `tex1`/`tex2` | Для S3O: `tex1` RGB + alpha=teamcolor; `tex2` R=glow, G=reflectivity, A=alpha |
| Текстура перевёрнута по вертикали | DDS вне `unitpics` переворачивается (`flipDDS`) | Учитывайте переворот при экспорте/раскладке |
| Модель тёмная, хотя текстура верная | Нулевые/битые нормали или шейдер/GL state | Проверьте нормали; с 2025.01 учитывайте GL color state; проверьте шейдеры |
| glTF/GLB без текстур | PBR/встроенные материалы не используются | Задайте `tex1`/`tex2` в `<model>.lua`/`extras` и `unittextures/` |
| `--textureatlas` не создал файлы | Запущен headless или неверный рабочий каталог | Запускайте обычный `spring`; ищите `textureatlasN.tga` в writable data-dir |

??? note "Внутреннее устройство движка (C++)"
    - Поиск/кэширование текстур и dummy-битмап:
      [`S3OTextureHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L110-L180).
    - Декодирование изображений:
      [`Bitmap.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1228-L1410).
    - Порядок `tex1`/`tex2` в S3O:
      [`S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L58-L64).

## Ограничения

- Внешние причины (драйвер/шейдер мода) не видны по исходникам движка;
  проверяйте на чистой копии игры со стандартными шейдерами.
- Палитровые изображения не рекомендуются (расхождение кода и migration
  guide; см. [../file-formats/textures.md](../file-formats/textures.md)).
- В этом окружении реальные текстуры не проверялись (`PARTIAL`).

## Связанные разделы

- [../file-formats/textures.md](../file-formats/textures.md),
  [../file-formats/models.md](../file-formats/models.md)
- [../textures/index.md](../textures/index.md),
  [../textures/formats.md](../textures/formats.md),
  [../textures/alpha-and-mipmaps.md](../textures/alpha-and-mipmaps.md)
- [model-not-loading.md](model-not-loading.md),
  [wrong-pivots.md](wrong-pivots.md)

??? info "Источники и проверка достоверности"
    - `rts/Rendering/Textures/Bitmap.cpp`, `S3OTextureHandler.cpp`,
      `nv_dds.cpp`, `rts/Rendering/Models/S3OParser.cpp`,
      `IModelParser.cpp`, `rts/Textures/*`.
    - Поведение поиска/декодирования и форматы подтверждены по
      pinned-исходникам (`VERIFIED_SOURCE`); визуальная проверка не
      выполнялась (`PARTIAL`).

## Следующий шаг

Если текстура на месте, но часть модели не отображается или не анимируется,
смотрите [missing-model-pieces.md](missing-model-pieces.md).
