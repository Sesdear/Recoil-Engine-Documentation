# Alpha, прозрачность и mipmaps

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `ModelFragProgGL4.glsl`, `ModelDrawerState.cpp`, `S3OTextureHandler.cpp`, `Bitmap.cpp`, `TextureCreationParams.cpp`, `NamedTextures.cpp`.

Страница объясняет, как в Recoil устроены прозрачность моделей (`alpha`/`opacity`), альфа-проходы, mipmaps и фильтрация текстур. Здесь же практические рекомендации по настройке и проверке в игре.

## Alpha в моделях

В шейдере моделей действует жёсткое правило:

- `texColor1.a` — **маска team color**, не прозрачность;
- `texColor2.a` — 1-bit opacity: `alpha = 0`, если `tex2.a < 0.5`, иначе `teamCol.a`.

Фрагмент шейдера (упрощённо):

```glsl
vec4 texColor1 = texture(tex1, uvCoord.xy);
vec4 texColor2 = texture(tex2, uvCoord.xy);

float alpha = teamCol.a * float(texColor2.a >= 0.5);
if (AlphaDiscard(alpha))
    discard;

texColor1.rgb = mix(texColor1.rgb, teamCol.rgb, texColor1.a);
```

- **`AlphaDiscard`** контролируется uniform `alphaCtrl = (ref, testGT, testLT, alwaysPass)`; в `CModelDrawerStateGL4::Enable` выставляется `(0.5, 1, 0, 0)` для opaque и `(0.1, 1, 0, 0)` для alpha-прохода (`gtThreshold = mix(0.5, 0.1, alphaPass)`) — то есть discard при `alpha <= threshold`.
- **Alpha-проходы моделей:**
  - `DrawOpaquePass`: непрозрачные юниты/фичи; `teamColorAlpha=1.0`; alpha cutoff 0.5.
  - `DrawAlphaPass`: юниты с `IsAlpha()` (включая `IsCloaked()`/прозрачные состояния) и фичи с `IsAlpha()`/`drawAlpha` с блендингом `GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA`, `glDepthMask(GL_FALSE)`, cutoff 0.1; `alphaValues.x = max(0.11, min(1, 1 - UnitTransparency))`, `.y/.z` для ghosted построек.
  - Water alpha pass мир делится clip-plane'ами (ниже/выше воды, см. [rendering/water-sky-fog.md](../rendering/water-sky-fog.md)).
- Для произвольных текстур Lua/CEG alpha работает по обычным правилам GL-блендинга/alpha-test; модели используют описанную выше схему.

### Загрузка alpha в `CBitmap`

- Если у исходного изображения нет альфа-канала или `forceReplaceAlpha=true`, вызывается `ReplaceAlpha(defaultAlpha)` (по умолчанию 1.0).
- 3DO-текстуры загружаются с `defaultAlpha = 30/255` и `forceReplaceAlpha=true`; исходный alpha переносится в reflectivity (`texture2.G`).
- `InvertAlpha()` меняет `a = max - a` (только для 4-канальных bitmap) — используется для `invertteamcolor` на `texture1` в Assimp/glTF.
- `CBitmap::Load` для DevIL-форматов делает `ilConvertImage` в 4 канала по умолчанию; для DDS alpha встроен в формат.

## Mipmaps и фильтрация

### S3O/ASS/S3OTextureHandler

- `CS3OTextureHandler` вызывает `bitmap->CreateMipMapTexture()` без аргументов → `reqNumLevels=0`, `aniso=0`, `lodBias=0`, `linearMipMapFilter=true`, `linearTextureFilter=true`.
- `GetReqNumLevels()` = `bit_width(max(xsize, ysize))` — полная цепочка до 1×1.
- Фильтры по умолчанию: min `GL_LINEAR_MIPMAP_LINEAR`, mag `GL_LINEAR`; wrap `GL_REPEAT`.
- Для сжатых DDS: mipmaps из файла загружаются как есть; `HandleDDSMipmap` вызывает `glGenerateMipmap`, только если в файле нет mipmap-уровней и фильтр mipmapped. BC7-файлы без mipmaps могут генерировать их на GPU.
- `CS3OTextureHandler::Reload()` пересоздаёт текстуры с теми же параметрами, сохраняя texID.

### Другие пути

- **Атласы** `CTextureAtlas`/`CTextureRenderAtlas`: `linearMipMapFilter=true`, `linearTextureFilter=true`, mipmaps генерируются (`ProduceMipmaps()` после загрузки), max tex level у атласов CEG установлен в `4` (`SetMaxTexLevel(4)`); атласы 3DO — `DEFAULT_NUM_OF_TEXTURE_LEVELS = 4`.
- **Named textures** (`CNamedTextures` с qualifiers `:...:`): qualifiers позволяют выбрать nearest/linear, `mipnear` (`m`), anisotropy (`a`), clamp (`c`), border (`b`), resize (`rW,H`), tint (`tR,G,B`), invert (`i`), greyscale (`g`):
  - `:n:` nearest, `:l:` linear (без mipmaps: `needMipMaps = !(nearest || linear) || mipnear`; при `:m:` mipnear включает mipmaps с `GL_NEAREST_MIPMAP_NEAREST`/`GL_LINEAR_MIPMAP_NEAREST` в зависимости от фильтра);
  - `:a:` anisotropy = `globalRendering->maxTexAnisoLvl` (`GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT`);
  - `:c:` wrap `GL_CLAMP_TO_EDGE`, `:b:` border color белый;
  - `:rW,H:` resize; `:tR,G,B:` tint; `:i:` invert; `:g:` grayscale.
- **Lua `gl.CreateTexture`**: параметры `min_filter` (default `GL_LINEAR`), `mag_filter` (default `GL_LINEAR`), `wrap_s/wrap_t/wrap_r` (default `GL_REPEAT`), `lodBias`, `aniso`, `format` (default `GL_RGBA8`), `samples` (фактически берётся `globalRendering->msaaLevel`), `border`, `fbo`, `fboDepth`, `compareFunc`.
- **Lua `gl.GenerateMipmap(texName)`** — явная генерация mipmaps для Lua-текстуры (если доступна `glGenerateMipmapEXT`); `gl.RenderToTexture` не генерирует mipmaps автоматически.
- **GLSL Texture2D/2DArray** (`Texture.cpp`): `numLevels = reqNumLevels <= 0 ? bit_width(max(w,h)) : reqNumLevels`; при `GLAD_GL_ARB_texture_storage && !wantCompress` используется `glTexStorage2D/3D`, иначе `glTexImage2D/3D`; `GL_TEXTURE_BASE_LEVEL=0`, `GL_TEXTURE_MAX_LEVEL=numLevels-1`; mipmaps — `ProduceMipmaps()` → `glGenerateMipmap` (с workaround `glEnable/Disable` при `amdHacks`).
- **Cube maps** (`CubeMapHandler`): `CubeTexGenerateMipMaps` default false; при включении генерируются mipmaps для reflection/specular cubemap.

## Практические рекомендации

- Для моделей S3O/ASS всегда задавайте `texture2` с alpha=255 на видимых и alpha<128 на прозрачных участках; для полупрозрачности используйте alpha-проход/alpha material, а не `texture2.a`.
- DDS с mipmaps предпочтительнее для моделей/карты: меньше aliasing и меньше cost при `LinearMipmapLinear`.
- Для UI/пиксель-арта используйте `gl.CreateTexture(..., {min_filter=GL.NEAREST, mag_filter=GL.NEAREST})` или qualifiers `:n:`/`:l:`.
- Помните, что `gl.CreateTexture` с `GL_LINEAR` без mipmap всё равно использует `GL_LINEAR` min filter (без mipmaps); генерация mipmaps нужна только при mipmap-фильтрах.
- Для проверки в игре: полупрозрачные юниты (например, невидимые/клоакированные) должны рисоваться в alpha-проходе; модель с `texture2.a < 0.5` должна «отбрасывать» пиксели. Проверьте `infolog.txt` на предупреждения о текстурах.

## Типичные ошибки

| Симптом | Причина | Как исправить |
| --- | --- | --- |
| Модель «дырявая» | `texture2.a < 0.5` на видимых участках | Выставить `A=255` на непрозрачных пикселях |
| Прозрачность не работает | Пытаются сделать полупрозрачность через `texture2.a`, но это 1-bit cutoff | Использовать alpha-проход (юнит с `IsAlpha()`/прозрачностью) или alpha-материал |
| Team color пропал | Маска записана в `texture2`/RGB или инвертирована `invertteamcolor` | Маска в `texture1.a`; проверить `invertteamcolor` |
| Текстура мыльная/мигает вдали | Нет mipmaps или неподходящий фильтр | Сохранить DDS с mipmaps или вызвать `gl.GenerateMipmap`/задать mipmap-фильтр |
| UI-текстура размытая | `GL_LINEAR` по умолчанию | Задать `GL.NEAREST` в `gl.CreateTexture` или `:n:` |
| Полупрозрачные пиксели исчезают в alpha-проходе | После `tex2.a >= 0.5` используется `teamCol.a` (зависит от прозрачности юнита), затем cutoff 0.1 | Проверить `alphaValues.x`/`UnitTransparency` и шейдер |

## Связанные разделы

- [Форматы](formats.md)
- [Team color](team-color.md)
- [S3O Texture Handler](s3o-texture-handler.md)
- [Ограничения и VRAM](limits-vram.md)
- [Материалы: alpha‑проход](../materials/index.md)

## Следующий шаг

Узнайте, как задать цвет команды и палитру: [Team color и пользовательские цвета](team-color.md).

??? info "Источники и проверка достоверности"
    - [ModelFragProgGL4.glsl:93-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl#L93-L102), [ModelFragProgGL4.glsl:66-71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl#L66-L71) — формула alpha и `AlphaDiscard`.
    - [ModelDrawerState.cpp:455-480, 252-270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerState.cpp#L252-L270) — alpha-проходы, `teamColorAlpha`, `alphaValues`.
    - [S3OTextureHandler.cpp:66-90, 175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L66-L90), [Bitmap.cpp:1133-1136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1133-L1136), [Bitmap.cpp:1425-1435](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1425-L1435), [Bitmap.cpp:1761-1801](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1761-L1801), [Bitmap.cpp:1860-1868](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1860-L1868).
    - [3DOTextureHandler.cpp:261-299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/3DOTextureHandler.cpp#L261-L299), [NamedTextures.cpp:128-243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/NamedTextures.cpp#L128-L243), [LuaOpenGL.cpp:4366-4433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4366-L4433), [TextureCreationParams.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureCreationParams.cpp).
    - Статус `VERIFIED_SOURCE`.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Rendering/Textures/S3OTextureHandler.cpp#L175](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L175)
