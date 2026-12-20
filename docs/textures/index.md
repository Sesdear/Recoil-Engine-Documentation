# Текстуры

Если модель появилась, но выглядит белой или неправильного цвета, оставьте геометрию как есть и проверьте, какую текстуру она запрашивает. Начните с одной легко различимой текстуры: так проще понять, загрузился ли нужный файл.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по исходникам `2026.11.11`; отдельные форматы DevIL — `PARTIAL`.

Эта страница объясняет, как устроены текстуры Recoil, как подключить их к S3O/glTF-модели и настроить team color, какие форматы поддерживаются и как проверить результат в игре. Для углублённого изучения — ссылки на остальные страницы раздела.

## Что это такое

**Текстура** — изображение (обычно 2D), которое накладывается на поверхность модели или рисуется в интерфейсе. В Recoil модели S3O, glTF и Assimp используют не одну, а **пару текстур** с фиксированными каналами:

| Текстура | Каналы | Назначение |
| --- | --- | --- |
| `texture1` (`tex1`) | RGB — диффузный цвет; A — маска team color | Основной цвет поверхности; там, где alpha = 1, цвет заменяется цветом команды |
| `texture2` (`tex2`) | R — self-illumination (свечение); G — reflectivity (отражение/блик); A — 1-bit opacity | Свечение, отражения и отсечение прозрачных участков (`A >= 0.5` — непрозрачный пиксель) |

Важно: **alpha-канал `texture1` — это не прозрачность**, а маска team color. Прозрачность задаёт `texture2.a` (жёсткое отсечение по порогу 0.5) и альфа-проход/материал.

## Зачем это нужно

- **Внешний вид модели.** Без текстур `texture1` заменяется красным dummy-пикселем, а `texture2` — чёрным непрозрачным: модель будет выглядеть однотонной.
- **Цвет команды.** Маска в `texture1.a` автоматически окрашивает нужные участки (полосы, эмблемы) в цвет команды игрока.
- **Свечение и блики.** `texture2` позволяет сделать окна/двигатели светящимися и задать металлические блики без собственного шейдера.
- **Атласы и UI.** Для эффектов, декалей, иконок и виджетов используются атласы и Lua-текстуры (`gl.CreateTexture`, `gl.RenderToTexture`).

Пример из учебного проекта: `starter_unit.tga` из шаблона `rts-starter` — TGA 32 бита, RGB которой задаёт цвет корпуса, а alpha — полосу team color. В проекте [04-first-unit-model](../projects/04-first-unit-model.md) та же схема используется для S3O-модели `model_unit.s3o`.

## Как это работает

1. Для S3O имена текстур хранятся внутри `.s3o` (`texture1`, `texture2`); для glTF/Assimp — в метаданных (`tex1`, `tex2` в scene extras или `<model>.lua`).
2. Движок ищет файл: для S3O сначала как указано, затем `unittextures/<имя>`; для glTF — только в `unittextures/`.
3. Файл читается в `CBitmap`: `.dds` (в нижнем регистре) — через `nv_dds`, остальные форматы — через DevIL. DDS вне `unitpics` переворачивается по вертикали.
4. `S3OTextureHandler` (для всех моделей, кроме 3DO) кэширует отдельные GL-текстуры и пары `(tex1, tex2)`, создаёт mipmaps и привязывает пару при отрисовке: `tex1` на texture unit 0, `tex2` на unit 1.
5. Атласы (`CTextureAtlas`, `CTextureRenderAtlas`, `$explosions`, `$groundfx`, `$decals`, `$icons`) и Lua-текстуры работают отдельными путями — см. [texture-atlases.md](texture-atlases.md) и [texture-reference-strings.md](texture-reference-strings.md).

```mermaid
flowchart LR
    A["model.s3o / meta tex1,tex2"] --> B["Поиск файла: имя или unittextures/"]
    B --> C["CBitmap: DDS → nv_dds, иначе DevIL"]
    C --> D["Mipmaps и GL-текстура"]
    D --> E["Пара S3OTexMat: tex1 (unit 0), tex2 (unit 1)"]
    E --> F["Шейдер модели: mix(diffuse, teamColor, tex1.a)"]
```

## Практическая реализация

### 1. Текстуры для S3O-модели

1. Создайте (или возьмите из шаблона) два изображения и положите их в `unittextures/`:

   ```text
   minimal-game.sdd/
   ├── objects3d/starter_tank.s3o
   └── unittextures/
       ├── starter_unit.tga   # RGB = диффуз, A = маска team color
       └── starter_unit2.tga  # R = glow, G = reflectivity, A = opacity
   ```

2. Имена должны совпадать со строками, записанными в заголовке S3O (`texture1`/`texture2`). В `rts-starter` модель ссылается на `starter_unit.tga`; в проекте 04 — на `model_unit.tga`.

3. Если вы генерируете S3O скриптом, указывайте имена при записи:

   ```python
   model = s3o.S3OModel(header=s3o.S3OHeader(), root=root,
                        texture1="model_unit.tga", texture2="model_unit2.tga")
   s3o.write_s3o(model, "objects3d/model_unit.s3o")
   ```

4. Для glTF/Assimp (S3O-заголовка нет) создайте метафайл рядом с моделью, например `objects3d/model.lua`:

   ```lua
   return {
       tex1 = "model_1.dds", -- ищется только в unittextures/
       tex2 = "model_2.dds",
   }
   ```

### Как подключить PNG-текстуру {#png-textures}

**PNG можно использовать напрямую.** Переводить файл в TGA или DDS не нужно. Чтобы перекрасить готовую модель, сначала замените только основную текстуру: у неё должен быть тот же рисунок UV-развёртки (то же расположение деталей на изображении). Вторую текстуру на первом шаге лучше оставить прежней.

Допустим, у вас есть `beacon.s3o` и новый файл `beacon_color.png`:

```text
MyGame.sdd/
├── objects3d/
│   └── beacon.s3o
├── unittextures/
│   ├── beacon_color.png
│   └── beacon_material.tga  # вторая текстура из исходной модели
└── units/
    └── beacon.lua
```

**Если модель S3O:**

1. Положите PNG в `unittextures/` в корне игры.
2. Откройте модель в редакторе S3O. В поле **Texture 1** (`texture1`) укажите `beacon_color.png` с расширением, без префикса `unittextures/`. В **Texture 2** (`texture2`) оставьте имя действующей второй текстуры. Сохраните или заново экспортируйте `beacon.s3o`: эти имена записываются **внутрь файла модели**.
3. Проверьте, что в определении юнита `units/beacon.lua` есть поле `objectName = "beacon.s3o",`. Это ссылка на модель, а не на PNG. Менять остальные поля рабочего юнита не нужно.

**Если модель GLB или glTF:**

Положите текстуры в ту же папку `unittextures/`, а рядом с моделью создайте Lua-метафайл. Для **`objects3d/beacon.glb`** это **`objects3d/beacon.glb.lua`**:

```lua
return {
    tex1 = "beacon_color.png",
    tex2 = "beacon_material.tga",
}
```

В определении юнита укажите `objectName = "beacon.glb",`. Для `.gltf` используйте `beacon.gltf` и `beacon.gltf.lua`. Если метафайл уже есть, измените только `tex1` и при необходимости `tex2`, сохранив остальные настройки модели. Текстура, видимая в Blender, сама по себе не подключает `tex1` в Recoil: укажите её явно в метафайле либо в свойствах сцены при экспорте.

**Как проверить:** перезапустите игру с обновлёнными файлами и создайте юнит. Для первого теста удобно взять PNG с заметным рисунком, чтобы сразу отличить его от старого материала. Если вместо него красная модель, найдите в `infolog.txt` строку `could not load primary texture`: она покажет, какое имя движок пытался открыть. Сверьте написание, расширение и содержимое игрового архива. Если вся модель окрасилась в цвет команды, проверьте альфу первой текстуры: в обычной S3O-модели это **маска цвета команды**, а не прозрачность. Прозрачные участки модели задаются альфой второй текстуры; второй слот тоже может ссылаться на PNG, но не копируйте в него цветовую текстуру без подготовки каналов.

??? info "Источники и проверка достоверности"

    Пути и слоты сверены с [парсером S3O](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L55-L68), [загрузчиком текстур](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L145-L159) версии 2026.11.11 и [руководством по импорту glTF](https://recoilengine.org/docs/guides/getting-started/blender-gltf-import/).

### 2. Как сделать маску team color

- В `texture1` (RGB) нарисуйте нужные цвета, а в **alpha-канале** — белую маску (`A = 255`) там, где должен быть цвет команды, и `A = 0` на остальной поверхности.
- `texture2.a = 255` на непрозрачных участках и `0` на полностью вырезанных. Не используйте `texture2.a` для полупрозрачности — для этого есть alpha-проход/материал.
- Настройте `texture2`:
  - `R` — self-illumination (свечение, добавляется после освещения);
  - `G` — reflectivity (смешивание с cubemap-отражением и усиление блика);
  - `A` — 1-bit opacity.

### 3. Проверка в игре

1. Запустите тестовый матч с вашей игрой.
2. Спавните юнита (`/cheat`, `/give <unitname>`). Ожидаемый результат: модель отображается с текстурой; участки маски `texture1.a` окрашены в цвет команды (проверьте на двух командах/цветах).
3. В `infolog.txt` не должно быть `could not load primary texture` и предупреждений о ненайденных файлах.
4. Для Lua-текстур и атласов — проверьте отрисовку в `DrawScreen`/`DrawWorld` и возврат ошибок из `gl.GetShaderLog()`/`gl.TextureInfo()`.

### 4. Форматы файлов

| Формат | Статус | Примечание |
| --- | --- | --- |
| DDS (`DXT1/DXT3/DXT5`, `BC4/BC5/BC7`, half-float, RGBA) | `VERIFIED_SOURCE` | Рекомендуется для моделей и больших текстур; поддерживает mipmaps и сжатие; BC7 не переворачивается |
| PNG | обычный практический выбор | RGBA/RGB через DevIL |
| TGA | `VERIFIED_SOURCE` | BGRA; поддерживает alpha; используется в учебных примерах |
| BMP | `VERIFIED_SOURCE` | 3DO-атлас, buildpics |
| JPG/JPEG | `VERIFIED_SOURCE` | без alpha |
| PCX | `VERIFIED_SOURCE` только как fallback buildpic | зависит от DevIL |
| TIFF, HDR, EXR | `PARTIAL` | перечислены в списке DevIL, фактическая сборка не проверялась |
| GIF, WEBP, SVG | `UNSUPPORTED`/не проверялось | не заявлены в коде |

Правила загрузки:

- `.dds` в нижнем регистре идёт в `nv_dds`; `.DDS` (верхний регистр) и остальные файлы — в DevIL, который определяет формат по содержимому.
- DDS вне пути `unitpics` переворачивается по вертикали при загрузке.
- Для моделей S3O/glTF/Assimp mipmaps генерируются до полной цепочки (`min_filter = GL_LINEAR_MIPMAP_LINEAR`, `mag_filter = GL_LINEAR`).
- Для атласов `CTextureAtlas::AddTexFromFile` требуется **несжатый** bitmap с 4 каналами; сжатый DDS туда не подходит.

### 5. Атласы и Lua-текстуры

- **Атласы** (`gl.CreateTextureAtlas`, `gl.AddAtlasTexture`, `gl.FinalizeTextureAtlas`, `gl.GetAtlasTexture`) упаковывают много картинок в одну текстуру; имя атласа `"*N"` можно использовать как ссылку на текстуру. Встроенные атласы: `$explosions`, `$groundfx`, `$decals`, `$icons`/`$icons0`/`$icons1`.
- **Lua-текстура** создаётся `gl.CreateTexture(w, h, { format = GL.RGBA8, ... })`, возвращает имя `"!N"`; рисовать в неё можно через `gl.RenderToTexture`.
- **Ссылочные строки** `%id:0/1`, `$name`, `:qualifiers:path` описаны в [texture-reference-strings.md](texture-reference-strings.md).

Быстрый старт (внутри draw call-in):

```lua
-- Создать 256x256 RGBA8 текстуру и нарисовать в неё (в Draw call-in)
local tex = gl.CreateTexture(256, 256, {
    format = GL.RGBA8,
    min_filter = GL.LINEAR,
    mag_filter = GL.LINEAR,
    wrap_s = GL.CLAMP_TO_EDGE,
    wrap_t = GL.CLAMP_TO_EDGE,
})

gl.RenderToTexture(tex, function()
    gl.Clear(GL.COLOR_BUFFER_BIT, 0.1, 0.2, 0.3, 1.0)
end)

gl.Texture(tex) -- привязка на texture unit 0
```

## Пример кода

Пример настройки текстуры модели через Lua-материал (полный контекст — [materials/index.md](../materials/index.md)):

```lua
-- В LuaUI-виджете или LuaRules (unsynced объект)
local unitID = Spring.GetSelectedUnits()[1]
local unitDefID = Spring.GetUnitDefID(unitID)

local mat = {
    shader = "S3O",                  -- встроенный шейдер моделей
    texunit0 = "%" .. unitDefID .. ":0", -- texture1 этого UnitDef
    texunit1 = "%" .. unitDefID .. ":1", -- texture2 этого UnitDef
    order = 0,
    culling = GL.BACK,
}
Spring.UnitRendering.SetLODCount(unitID, 1)
Spring.UnitRendering.SetMaterial(unitID, 1, "opaque", mat)
```

Для генерации собственной S3O-текстуры с маской team color используйте `write_tga` из `examples/projects/04-first-unit-model/tools/generate_assets.py`: RGB задаёт базовый цвет, а alpha — маску (`255` на полосе team color, `0` в остальных местах).

## Описание параметров

### Каналы модельных текстур

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
| --- | --- | --- | --- | --- |
| `texture1.rgb` | цвет 0..1 | — | Диффузный цвет поверхности | цвет корпуса танка |
| `texture1.a` | маска 0..1 | `0` | Маска team color (`1` — цвет команды, `0` — диффуз) | `mix(diffuse, teamColor, tex1.a)` |
| `texture2.r` | яркость 0..1 | `0` | Self-illumination (свечение) | светящиеся окна |
| `texture2.g` | коэффициент 0..1 | `0` | Reflectivity: отражение cubemap и усиление specular | металлический блеск |
| `texture2.a` | порог 0..1 | `0` | 1-bit opacity: пиксель отбрасывается при `< 0.5` | непрозрачный корпус = 255 |

### Параметры `gl.CreateTexture`

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
| --- | --- | --- | --- | --- |
| `format` | GL-константа | `GL_RGBA8` | Внутренний формат текстуры; `GL.RGBA`/`GL.ALPHA` устарели и трактуются как `GL_RGBA8` | `format = GL.R8` |
| `min_filter` | GL-константа | `GL_LINEAR` | Фильтр уменьшения | `min_filter = GL.NEAREST` |
| `mag_filter` | GL-константа | `GL_LINEAR` | Фильтр увеличения | `mag_filter = GL.LINEAR` |
| `wrap_s`, `wrap_t`, `wrap_r` | GL-константа | `GL_REPEAT` | Режим повтора по осям | `wrap_s = GL.CLAMP_TO_EDGE` |
| `lodBias` | number | `0` | Смещение выбора mipmap | `lodBias = 0.5` |
| `aniso` | number | `0` | Анизотропия | `aniso = 4` |
| `samples` | number | — | Фактически используется `globalRendering->msaaLevel` | — |
| `fbo`, `fboDepth`, `compareFunc`, `border` | mixed | — | Параметры FBO/тени/границы | `fbo = true` |

### Ключи метаданных моделей

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
| --- | --- | --- | --- | --- |
| `tex1`, `tex2` | string | `""` | Имена файлов в `unittextures/` (glTF/Assimp) | `tex1 = "unit_1.dds"` |
| `fliptextures` | bool | `true` Assimp / `false` glTF | Перевернуть текстуру по Y | `fliptextures = false` |
| `invertteamcolor` | bool | `true` Assimp / `false` glTF | Инвертировать alpha-маску `tex1` | `invertteamcolor = false` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Красная модель + `could not load primary texture` | Не найдена `texture1` | Положить файл в `unittextures/` или исправить имя в S3O/метафайле |
| Модель чёрная без деталей | Не найдена `texture2` или в ней `G/R/A` нулевые | Задать `texture2`; проверить каналы (R — glow, G — reflectivity, A — opacity) |
| Модель «дырявая» или невидимая | `texture2.a < 0.5` на видимых участках | Выставить `texture2.a = 255` для непрозрачных пикселей |
| Team color не применяется | Маска нарисована в RGB, а alpha пустая | Перенести маску в alpha-канал `texture1`; для Assimp учесть `invertteamcolor = true` |
| Текстура перевёрнута | DDS flip, `fliptextures`, ориентация UV | Проверить формат и настройки flip; BC7 не переворачивается |
| `AddTexFromFile` падает с `content_error` | В атлас пытаются положить сжатый DDS | Использовать несжатый PNG/TGA/BMP с alpha |
| `gl.Texture`/`gl.CreateTexture` не работает | Вызов вне draw call-in или неверная ссылка | Вызывать в `Draw*`; ссылка `!N` действует только в своём Lua handle, для других — `$pub:` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Загрузка и обработчики**

    Текстуры в Recoil загружаются через `CBitmap` (`Bitmap.cpp`), DevIL (OpenIL) для растровых форматов и собственный `nv_dds` для `.dds`. Поверх текстов работают:

    - `S3OTextureHandler` — две текстуры моделей S3O/ASS/glTF (диффуз + team-color маска / glow+reflectivity+opacity);
    - `C3DOTextureHandler` — 3DO-атлас;
    - `CTextureAtlas` / `CTextureRenderAtlas` — атласы для Lua, CEG, декалей;
    - `CNamedTextures` — именованные/специальные текстуры и файлы с qualifiers;
    - Lua `gl.CreateTexture`, `gl.CreateTextureAtlas`, `gl.RenderToTexture`, FBO/RBO, `LuaTextures`.

    **`CBitmap::Load` и выбор загрузчика**

    1. `loadDDS = (FileSystem::GetExtensionLowerCase(filename) == "dds")` — только расширение в нижнем регистре (`.dds`) идёт в `nv_dds`;
    2. `.DDS` (верхний регистр) и остальные файлы идут в DevIL (`ilLoadL(IL_TYPE_UNKNOWN, bytes)`), который определяет формат по содержимому;
    3. для `.dds`: `flipDDS = filename.find("unitpics") == npos` — DDS вне `unitpics` переворачивается по вертикали; BC7 не может быть перевёрнут на уровне блоков — `nv_dds` логирует предупреждение и загружает как stored;
    4. файл читается целиком в буфер VFS; в headless-сборке DDS не декодируется (выделяется dummy);
    5. если файл не найден/невалиден — `AllocDummy()`, возврат `false`, ошибка/предупреждение в лог.

    **DDS (`nv_dds`)**

    | Категория | Формат DDS | GL internal format |
    | --- | --- | --- |
    | S3TC/DXT | `DXT1` | `GL_COMPRESSED_RGBA_S3TC_DXT1_EXT` |
    | | `DXT3` | `GL_COMPRESSED_RGBA_S3TC_DXT3_EXT` |
    | | `DXT5` | `GL_COMPRESSED_RGBA_S3TC_DXT5_EXT` |
    | BC4/BC5 | `ATI1`, `BC4U` | `GL_COMPRESSED_RED_RGTC1` |
    | | `ATI2`, `BC5U` | `GL_COMPRESSED_RG_RGTC2` |
    | DX10 (`FOURCC_DX10`) | `BC1_UNORM` | DXT1 |
    | | `BC2_UNORM` | DXT3 |
    | | `BC3_UNORM` | DXT5 |
    | | `BC4_UNORM` | RGTC1 |
    | | `BC5_UNORM` | RGTC2 |
    | | `BC7_UNORM` | `GL_COMPRESSED_RGBA_BPTC_UNORM` |
    | | `BC7_UNORM_SRGB` | `GL_COMPRESSED_SRGB_ALPHA_BPTC_UNORM` |
    | Half-float | `R16F`, `G16R16F`, `A16B16G16R16F`, DX10 `R16_FLOAT`, `R16G16_FLOAT`, `R16G16B16A16_FLOAT` | `GL_R16F`, `GL_RG16F`, `GL_RGBA16F` |
    | Uncompressed | 32-bit RGBA/RGB | `GL_BGRA` (4 компонента) |
    | | 24-bit RGB | `GL_BGR` (3 компонента) |
    | | 8-bit | `GL_LUMINANCE` (1 компонент) |

    - Поддерживаются 2D, 3D (volume, только несжатые) и cubemap DDS (6 faces); DX10 `arraySize != 1` отклоняется.
    - Mipmaps из файла сохраняются; если их нет и фильтр требует mipmap — `glGenerateMipmap` вызывается в `CBitmap::CreateDDSTexture` → `HandleDDSMipmap`.
    - BC7 в changelog 2026-09 отмечен как поддерживаемый (BC4/BC5/BC7); BC7 не переворачивается.
    - `CBitmap::Save` для сжатых DDS сохраняет через `ddsimage.save(filename)`.

    **Не-DDS файлы (DevIL)**

    `CBitmap::Load` передаёт буфер в `ilLoadL(IL_TYPE_UNKNOWN, ...)` и принимает форматы пикселей: `IL_RGBA`, `IL_RGB`, `IL_BGRA`, `IL_BGR`, `IL_COLOUR_INDEX`, `IL_LUMINANCE`, `IL_LUMINANCE_ALPHA` (индексированные конвертируются по палитре). Далее `ilConvertImage` приводит к `reqChannel` (по умолчанию 4 = RGBA) и `reqDataType` (по умолчанию `GL_UNSIGNED_BYTE`). Если alpha нет или `forceReplaceAlpha=true`, вызывается `ReplaceAlpha(defaultAlpha)`.

    В исходнике закомментирован список «минимальных форматов, которые должны быть доступны на всех платформах»: `IL_PNG, IL_JPG, IL_TGA, IL_DDS, IL_BMP, IL_TIF, IL_HDR, IL_EXR`, а fallback buildpic-загрузчик перечисляет `.dds/.png/.pcx/.bmp`. На практике набор определяется слинкованной DevIL.

    `CBitmap::Save` поддерживает расширения: `bmp`, `jpg`, `png`, `tga`, `tif`/`tiff`, `dds`, `pbm`/`pgm`/`ppm`/`pnm`, `hdr`, `raw`. Перед сохранением не-DDS изображение переворачивается по Y.

    **Загрузка в GPU и форматы**

    - `CBitmap::CreateTexture`: для сжатых DDS вызывает `CreateDDSTexture`; для остальных — `glTexParameteri(GL_TEXTURE_WRAP_S/T, GL_REPEAT)`, `lodBias`/`aniso` при необходимости, `RecoilBuildMipmaps(...)`, затем mag/min filter.
    - `GL::TextureCreationParams`: по умолчанию `linearMipMapFilter=true`, `linearTextureFilter=true`, `wrapMirror=true` (`GL_REPEAT`), `repeatMirror=false`, `reqNumLevels=0` (полная цепочка), `aniso=0`, `lodBias=0`. `GetMinFilter(numLevels)`: без mipmap — `GL_LINEAR/GL_NEAREST`; с mipmap — `GL_LINEAR_MIPMAP_LINEAR`/`GL_NEAREST_MIPMAP_NEAREST`/`GL_LINEAR_MIPMAP_NEAREST`.
    - **Важно:** `CBitmap::CreateTexture` принудительно ставит `GL_REPEAT` для wrap S/T; clamp нужно задавать отдельно (например, `CNamedTextures` qualifier `:c:` или Lua `gl.CreateTexture`/`ChangeTextureParams`).
    - `GL::Texture2D/Texture2DArray` (`Texture.cpp`) используются для современных текстур (FBO/атласы/инфо-текстуры): внутренние форматы `GL_RGBA8`, `GL_R8`, `GL_R16F`, `GL_RGBA16F`, `GL_DEPTH_COMPONENT32F` и др., `glTexStorage2D` при наличии `ARB_texture_storage` и `!wantCompress`, иначе `glTexImage2D` с `GetCompressedInternalFormat`.
    - `CompressTextures` (default `false`, safemode `true`): при наличии `ARB_texture_compression` `GL::GetCompressedInternalFormat` заменяет `GL_RGBA8/RGBA` → `GL_COMPRESSED_RGBA_ARB`, `GL_RGB8/RGB` → `GL_COMPRESSED_RGB_ARB`, `GL_LUMINANCE` → `GL_COMPRESSED_LUMINANCE_ARB`.
    - `CBitmap` поддерживает не только 8-bit: `dataType` может быть `GL_FLOAT`/`GL_UNSIGNED_SHORT` (карты высот), но большинство игровых текстур — RGBA8/UNORM.

    **Ограничения и особенности**

    - `TextureMemPoolSize` (default 512 MB) задаёт пул памяти для `CBitmap`; при 0 пул отключается.
    - DevIL не потокобезопасен; загрузка bitmap сериализуется мьютексом в `ITexMemPool`/`CBitmap::Load`.
    - Для моделей S3O/ASS используйте DDS (BC1/BC3/BC5/BC7) или PNG/TGA; для CEG/декалей предпочтительны DDS/PNG, но `CTextureAtlas::AddTexFromFile` требует **несжатый** bitmap с 4 каналами (`bitmap.channels == 4 && !bitmap.compressed`, иначе `content_error`).
    - Lua `gl.CreateTexture(..., {format=GL.RGBA})` или `GL.ALPHA` устарели и трактуются как `GL_RGBA8` с предупреждением (`ResolveLegacyTexFormat`); указывайте `GL.RGBA8`/`GL.R8` и т. д.

??? info "Источники и проверка достоверности"
    - [Bitmap.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.h), [Bitmap.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp) — `Load`, `Save`, `CreateTexture`, `CreateDDSTexture`, `ReplaceAlpha`, `InvertAlpha`, mipmaps.
    - [nv_dds.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/nv_dds.cpp) — DDS-форматы, flip, BC7.
    - [Texture.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Texture.cpp), [TextureCreationParams.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureCreationParams.cpp), [TextureFormat.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureFormat.cpp) — GL-текстуры и сжатие.
    - [Bitmap.cpp:1221-1310](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1221-L1310), [Bitmap.cpp:1320-1415](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1320-L1415), [Bitmap.cpp:1725-1777](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1725-L1777) — детали загрузки и создания.
    - [LuaOpenGL.cpp:4297-4433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4297-L4433), [LuaOpenGL.cpp:1215-1233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1215-L1233) — `gl.CreateTexture` и legacy-форматы.
    - Сгенерированный справочник: [docs/lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md) и соседние `gl-*.md`.
    - Учебные ассеты: `examples/templates/rts-starter/unittextures/starter_unit.tga`, `examples/projects/04-first-unit-model/tools/generate_assets.py`.

## Документы раздела

| Документ | Содержание |
| --- | --- |
| [formats.md](formats.md) | Читаемые форматы изображений, DDS-сжатия, загрузка/сохранение, сжатие текстур |
| [texture-atlases.md](texture-atlases.md) | `CTextureAtlas`, аллокаторы, Lua API, `$explosions`/`$groundfx`/`$icons`/`$decals`, `CTextureRenderAtlas` |
| [team-color.md](team-color.md) | Team color в S3O/3DO/шейдерах, `SetTeamColor`, custom palette, `invertteamcolor` |
| [alpha-and-mipmaps.md](alpha-and-mipmaps.md) | Alpha-канал/маска в моделях, opacity cutoff, mipmaps, фильтрация, анизотропия |
| [s3o-texture-handler.md](s3o-texture-handler.md) | Кэширование и загрузка пары текстур S3O, fallback, `Reload`, `LoadModelTextures` |
| [texture-reference-strings.md](texture-reference-strings.md) | Строки-ссылки `!`, `*`, `%`, `#`, `$`, qualifiers, `$pub:`, `^` (удалён) |
| [limits-vram.md](limits-vram.md) | Лимиты, настройки памяти, оценка VRAM, `TextureMemPoolSize`, `CompressTextures` |

## Связанные материалы

- [Модели](../models/index.md) — `objectName`/`object` и пайплайн загрузки моделей.
- [S3O — спецификация](../models/s3o-spec.md) — где хранятся имена текстур.
- [Материалы](../materials/index.md) — `texunitN`/`texunits` и ссылки на текстуры.
- [Рендеринг](../rendering/index.md) — спрайты, FBO и атласы.
- [Проект 04: модель юнита](../projects/04-first-unit-model.md) — TGA с маской team color.

## Следующий шаг

Узнайте, как применять к моделям собственные шейдеры и материалы, — переходите к разделу [Материалы](../materials/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Модели](../models/index.md){ .md-button }

[Далее: Материалы →](../materials/index.md){ .md-button .md-button--primary .lesson-next }

</div>
