# S3O Texture Handler

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по [S3OTextureHandler.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.h), [S3OTextureHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp), [ModelDrawerHelpers.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerHelpers.cpp).

Страница описывает, как движок загружает, кэширует и привязывает пару текстур моделей S3O/glTF/Assimp, что происходит при отсутствии файла и как перезагрузить/догрузить текстуры из Lua.

## Что обслуживает `CS3OTextureHandler`

`CS3OTextureHandler textureHandlerS3O` обслуживает пары текстур для **всех** моделей типов S3O, Assimp и glTF (`model.type != MODELTYPE_3DO`; см. `CModelLoader::Upload` и `PreloadTexture` в парсерах). 3DO использует отдельный `C3DOTextureHandler`.

## Две текстуры на модель

Комментарий в начале `S3OTextureHandler.cpp` задаёт семантику пары:

- `texture1` — diffuse RGB + team color маска в alpha;
- `texture2` — glow (R), reflectivity (G), 1-bit alpha (A).

Имена берутся из `S3DModel::texs[0/1]`:

- S3O — из `header.texture1`/`texture2`;
- glTF — из метаданных `tex1`/`tex2`, приведённых к `unittextures/<name>`;
- Assimp — из regex-поиска/материалов/метаданных.

## Preload → Load: что происходит с файлами

### `PreloadTexture(model, invertAxis, invertAlpha)`

Вызывается парсером сразу после чтения заголовка/поиска текстур (до геометрии):

??? note "Внутреннее устройство движка (C++)"
    ```cpp
    LoadAndCacheTexture(model, 0, invertAxis, invertAlpha, true);
    LoadAndCacheTexture(model, 1, invertAxis, false, true); // tex2 alpha never inverted
    ```

На этапе preload:

- если текстура ещё не в `textureCache`/`bitmapCache`, она загружается в `CBitmap` (пытается `Load(name)`, затем `Load("unittextures/" + name)`);
- при отсутствии файла/ошибке создаётся dummy 1×1: `SColor(255*(texNum==0), 0, 0, 255*(1-invertAlpha))`: для `tex1` — красный (255,0,0,255), для `tex2` — чёрный (0,0,0,255); для `tex1` пишется предупреждение `could not load primary texture ...`;
- если `invertAxis` — `ReverseYAxis()`; если `invertAlpha` — `InvertAlpha()` (только для `tex1`, т. к. для `tex2` передаётся `false`);
- GL-текстура **не создаётся** (`texID=0`); параметры сохраняются в `textureCache[name]` (включая `invertAxis/invertAlpha` для последующего `Reload()`); bitmap остаётся в `bitmapCache`.

### `LoadTexture(model)`

Вызывается в `CModelLoader::Upload` (или из Lua `Spring.LoadModelTextures`):

- `LoadAndCacheTexture(..., preloadCall=false)` берёт bitmap из `bitmapCache` (или, если не был preload, загружает его сам; в non-headless есть `assert(preloadCall)` при отсутствии предзагрузки) и вызывает `CreateMipMapTexture()` (`GL_RGBA8`, mipmaps, linear, `GL_REPEAT`; для DDS — `CreateDDSTexture`);
- `texID` сохраняется в `textureCache`; bitmap удаляется из `bitmapCache`; возвращаются `tex1ID`, `tex2ID`;
- по паре ищется/создаётся `S3OTexMat` (`InsertTextureMat`) и назначается `model.textureType`.

`Upload` делает это под `CLoadLock`; `LoadTexture` берёт `CModelsLock`. Если `LoadAndCacheTexture` вызывается повторно (например, `Spring.LoadModelTextures`) и `texID` уже >0 — возвращается существующий ID.

### `Reload()`

`Reload()` проходит по `textureCache` с `texID != 0`, заново загружает файл (`name` или `unittextures/name`), применяет сохранённые `invertAlpha`/`invertAxis` и пересоздаёт текстуру в тот же GL ID (`CreateMipMapTexture(0,0,0, texData.texID)`); при ошибке загрузки пропускает запись.

## Использование при отрисовке

`CModelDrawerHelperS3O`/`CModelDrawerHelperASS`:

- opaque: `glActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D, texMat->tex2); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, texMat->tex1);`
- shadow pass: на `GL_TEXTURE0` биндится `texMat->tex2` (альфа-канал для alpha-test в тенях);
- 3DO helper биндит 3DO-атласы (`GetAtlasTex1ID/GetAtlasTex2ID`) и отключает backface culling (`PushRenderState: glDisable(GL_CULL_FACE)`), тогда как S3O/ASS оставляют culling включённым (`GL_BACK`).
- GL4-шейдер ожидает `tex1` на binding 0, `tex2` на binding 1 (`layout(binding=0/1) uniform sampler2D tex1/tex2` в `ModelFragProgGL4.glsl`).
- При отсутствии обеих текстур модель всё равно видна: `tex1` — красный dummy, `tex2` — чёрный непрозрачный (alpha=1).

## Lua

- `Spring.LoadModelTextures(modelName)` (unsynced; `LuaUnsyncedCtrl.cpp`) — ищет модель по точному `model.name` в `modelLoader.GetModelsVec()`, для не-3DO вызывает `textureHandlerS3O.LoadTexture(&model)` и возвращает `true`; для 3DO/не найдено — `false`; пустое имя — `nil`.
- В Lua-материалах/шейдерах текстуры модели доступны по ссылкам `%<unitDefID>:0`/`%<unitDefID>:1` (для feature: `%<-featureDefID>:0/1`); `%0:0`/`%0:1` — 3DO-атласы ([texture-reference-strings.md](texture-reference-strings.md)).
- `Spring.PreloadUnitDefModel(unitDefID)` / `PreloadFeatureDefModel(featureDefID)` — предзагрузка модели (включая текстуры в preload-фазе; окончательная загрузка текстур происходит при `Upload`).

Пример проверки загрузки текстур модели из LuaUI/гаджета:

```lua
-- modelName — точное имя модели, как в S3DModel::name (например, "objects3d/starter_tank.s3o" или имя из modelLoader)
local ok = Spring.LoadModelTextures("starter_tank.s3o")
Spring.Echo("textures loaded:", tostring(ok))
```

## Типичные ошибки

| Симптом | Причина | Решение |
| --- | --- | --- |
| `could not load primary texture ...` и красная модель | `tex1` не найден ни по имени, ни в `unittextures/` | положить текстуру в `unittextures/` или указать корректное относительное имя; помните, что glTF ищет только в `unittextures/` |
| Модель полностью чёрная/непрозрачная без деталей | `tex2` не найден → dummy чёрный A=1; либо `tex2` не содержит нужного G/R | задать `tex2`; R=glow, G=reflectivity, A=1-bit opacity |
| Модель невидима/дырявая | `tex2.a < 0.5` или неверный alpha | alpha ≥ 0.5 для непрозрачных участков; для прозрачных — alpha-материал |
| Team color не применяется/применяется наоборот | маска в `texture1.a`; для Assimp default `invertteamcolor=true` инвертирует alpha | проверить alpha-канал и `invertteamcolor` |
| Текстура перевёрнута | S3O не флипает; DDS флипается `nv_dds` (кроме BC7); Assimp default `fliptextures=true`, glTF default false | настроить `fliptextures`/UV/текстуру |
| `LoadModelTextures` вернул `false` | Модель 3DO, не найдена или имя не совпадает с `model.name` | Проверить точное имя и тип модели |
| Повторная загрузка текстур не обновляет картинку | `LoadTexture` возвращает существующий `texID`, если текстура уже загружена | Использовать `Reload` (или перезагрузку игры) для перечитывания файла |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Кэши и структуры**

    ```cpp
    struct S3OTexMat {
        int num;
        unsigned int tex1, tex2;
        unsigned int tex1SizeX, tex1SizeY;
        unsigned int tex2SizeX, tex2SizeY;
    };
    struct CachedS3OTex {
        unsigned int texID;
        unsigned int xsize, ysize;
        bool invertAxis;
        bool invertAlpha;
    };
    ```

    - `textures`: `std::vector<S3OTexMat>`, индексы 0 и 1 зарезервированы как dummy (`Init()` вставляет два пустых элемента); `GetTexture(num)` возвращает `nullptr`, если индекс вне диапазона; при успешной загрузке `model.textureType = num`.
    - `textureCache`: имя файла → `CachedS3OTex` (ID GL-текстуры, размеры, флаги).
    - `bitmapCache`: имя файла → `CBitmap` (CPU-битмап на этапе preload).
    - `textureTable`: `uint64_t` ключ `(tex1ID << 32) | tex2ID` → индекс `S3OTexMat`. Даже если обе текстуры уже загружены для других моделей, новая **пара** создаёт новую запись `S3OTexMat`.

    **Синхронизация**

    - `CModelLoader::Upload` вызывает `CS3OTextureHandler::LoadTexture` под `CLoadLock`; `LoadTexture` берёт `CModelsLock`.
    - В non-headless режиме при вызове `LoadAndCacheTexture` без предзагрузки срабатывает `assert(preloadCall)`.

    **Исходники**

    - [S3OTextureHandler.cpp:42-53, 74-89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L42-L53) — `Init`/`GetTexture`, dummy-слоты.
    - [S3OTextureHandler.cpp:66-90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L66-L90) — `Reload`.
    - [S3OTextureHandler.cpp:92-100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L92-L100), [S3OTextureHandler.cpp:100-127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L100-L127) — загрузка и блокировки.
    - [S3OTextureHandler.cpp:114-122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L114-L122), [S3OTextureHandler.cpp:207-226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L207-L226) — `textureTable`/`InsertTextureMat`.
    - [S3OParser.cpp:67-74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L67-L74) — вызов `PreloadTexture`.
    - [IModelParser.cpp:464-480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L464-L480) — вызов `LoadTexture` из `Upload`.
    - [ModelDrawerHelpers.cpp:198-283](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerHelpers.cpp#L198-L283) — привязка текстур при отрисовке.
    - [LuaUnsyncedCtrl.cpp:4942-4969](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4942-L4969) — `Spring.LoadModelTextures`.

??? info "Источники и проверка достоверности"
    Статус `VERIFIED_SOURCE`; пример Lua — иллюстративный (`DOCUMENTED`). См. также [S3O-спецификация](../models/s3o-spec.md), [glTF](../models/gltf.md), [Team color](team-color.md), [Alpha и mipmaps](alpha-and-mipmaps.md).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Rendering/Textures/S3OTextureHandler.cpp#L42-L89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L42-L89)

## Связанные разделы

- [Team color](team-color.md)
- [Alpha и mipmaps](alpha-and-mipmaps.md)
- [Форматы](formats.md)
- [S3O-спецификация](../models/s3o-spec.md)
- [glTF](../models/gltf.md)

## Следующий шаг

Настройте team color и палитру: [Team color и пользовательские цвета](team-color.md).
