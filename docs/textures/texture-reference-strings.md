# Ссылочные строки текстур

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по [LuaOpenGLUtils.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp), [NamedTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/NamedTextures.cpp), [LuaTextures.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTextures.h), [LuaAtlasTextures.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAtlasTextures.h).

Справочник по строкам-ссылкам на текстуры в Recoil: как сослаться на Lua-текстуру, атлас, текстуру модели, buildpic, встроенную или файловую текстуру с qualifiers. Такие строки используются в `gl.Texture(image)`, `gl.TextureInfo`, Lua-материалах (`texunitN`/`texunits`), шейдерных `textures = {[unit] = "..."}` и Lua-шейдерных параметрах.

## Быстрая шпаргалка

| Синтаксис | Значение | Тип `LuaMatTexture` |
| --- | --- | --- |
| `!<N>` | Lua-текстура текущего Lua handle (создана `gl.CreateTexture`, имя `"!N"`) | `LUATEX_LUATEXTURE` |
| `*<N>` | Lua-атлас текущего handle (`gl.CreateTextureAtlas`, имя `"*N"`) | `LUATEX_LUATEXTUREATLAS` |
| `%<id>:<0\|1>` | текстура модели: `id > 0` — `UnitDef` с этим ID, `id < 0` — `FeatureDef` с ID `-id`; `0/1` — `tex1`/`tex2`; `id == 0` — 3DO-атлас | `LUATEX_UNITTEXTURE1/2` |
| `#<unitDefID>` | build picture юнита (`unitpics/...`) | `LUATEX_UNITBUILDPIC` |
| `$<name>` | встроенная/специальная именованная текстура | разный `LUATEX_*` / `LUATEX_NAMED` |
| `$pub:<name>` | опубликованная Lua-текстура (`gl.PublishTexture`) | `LUATEX_PUBLISHED` |
| `:<qualifiers>:<path>` | файл через `CNamedTextures` с модификаторами (nearest/linear/clamp/...) | `LUATEX_NAMED` |
| `^<unitDefID>` | **удалён** в 2025-06 | — |

> **Внимание:** в статье движка `texture-reference-strings.md` всё ещё упоминается `^<id>` как иконка; по исходникам `2026.11.11` такая обработка отсутствует. В changelog `2025-06` прямо указано: «removed `^123` style texture referencing for unit def icons for `gl.Texture` and similar interfaces». Строка `^123` попадёт в default-ветку как имя файла и, скорее всего, не загрузится (`UNSUPPORTED`/`REMOVED`). Используйте icon API (`$icons`, `Spring.AddUnitIcon`, `gl.DrawMiniMapIcons`).

Примеры использования:

```lua
gl.Texture("%35:0")                 -- texture1 UnitDef с ID 35
gl.Texture("%-12:1")                -- texture2 FeatureDef с ID 12
gl.Texture("%0:1")                  -- вторая 3DO-текстура
gl.Texture("#35")                   -- buildpic юнита 35
gl.Texture("$explosions")           -- атлас CEG
gl.Texture(":nc:bitmaps/my_ui.png") -- nearest + clamp
gl.Texture("$pub:my_tex")           -- опубликованная текстура
```

## `%<id>:<0|1>` — текстуры моделей

`ParseUnitTexture`:

- строка должна быть минимум 4 символа, после `%` парсится целое `id`, затем `:`, затем символ `'0'` или `'1'`;
- `id == 0` → 3DO-атлас (тип `LUATEX_3DOTEXTURE`; `'0'` → `data=1`, `'1'` → `data=2`; в `GetTextureID` data 1 → `textureHandler3DO.GetAtlasTex1ID()`, иначе `GetAtlasTex2ID()`);
- `id != 0`: `ParseModel(id)` — при `id > 0` `unitDefHandler->GetUnitDefByID(id)`, при `id < 0` `featureDefHandler->GetFeatureDefByID(-id)`; загружает модель (`LoadModel`) и берёт `model->textureType`; если `textureType == 0` (3DO или dummy) — возвращает `false`; иначе `texNum == '0'` → `LUATEX_UNITTEXTURE1`, `'1'` → `LUATEX_UNITTEXTURE2`;
- примеры: `%35:0` (tex1 unitDef 35), `%-12:1` (tex2 featureDef 12), `%0:1` (вторая 3DO-текстура).
- Для S3O/ASS/glTF текстуры хранятся в `textureHandlerS3O.GetTexture(texType)->tex1/tex2`.

## `#<unitDefID>` — buildpic

`ParseTextureImage` case `'#'`: парсит `unitDefID`, находит `UnitDef*`, тип `LUATEX_UNITBUILDPIC`; текстура создаётся лениво через `CUnitDrawerData::GetUnitDefImage` (загрузка `unitpics/<buildPic>` с fallback `.dds/.png/.pcx/.bmp`; см. [formats.md](formats.md)). Feature buildpics через `#` не поддерживаются.

## `!<N>` — Lua-текстуры handle'а

`LuaTextures::prefix = '!'`; `gl.CreateTexture(xsize, ysize, textureTable)` / `gl.CreateTexture(xsize, ysize, zsize, table)` возвращает строку `!<N>`, где `N` — локальный индекс в таблице `LuaTextures` данного Lua handle. Ссылка действительна в том же handle; для других handle опубликуйте текстуру (`$pub:`).

Параметры `Texture` table: `target`, `format` (default `GL_RGBA8`; `GL.RGBA`/`GL.ALPHA` устарели → `GL_RGBA8`), `min_filter` (default `GL_LINEAR`), `mag_filter` (default `GL_LINEAR`), `wrap_s`/`wrap_t`/`wrap_r` (default `GL_REPEAT`), `compareFunc`, `lodBias`, `aniso`, `samples` (игнорирует значение, использует `globalRendering->msaaLevel`), `border`, `fbo`, `fboDepth`.

`gl.PublishTexture(name, texName?)` публикует текстуру как `"$pub:" .. name` для всех Lua handle; `texName = nil` снимает публикацию; при попытке занять имя, принадлежащее другому handle, возвращает `false, error`.

## `*<N>` — Lua-атласы

`LuaAtlasTextures::prefix = '*'`; `gl.CreateTextureAtlas` возвращает `"*N"`. `gl.GetAtlasTexture("*N", "subname")` возвращает 5 чисел `x1,x2,y1,y2,pageNum`. Подробнее: [texture-atlases.md](texture-atlases.md).

## `$<name>` — встроенные/именованные текстуры

`GetLuaMatTextureType`:

| Группа | Ссылки |
| --- | --- |
| 3DO-атлас | `$units`, `$units1` → tex1; `$units2` → tex2 |
| Cube maps | `$specular`, `$reflection`, `$map_reflection`, `$sky_reflection` (реальный target — `GL_TEXTURE_CUBE_MAP`) |
| Scene target (`SceneTarget=hdr`) | `$scene_color`, `$scene_depth`, `$scene_tonemap_mask` (см. [rendering/postprocessing.md](../rendering/postprocessing.md)) |
| Shadow/depth | `$shadow`, `$shadow_color`, `$heightmap` (heightmap может вернуть `false`, если текстуры нет) |
| SMF | `$grass`, `$detail`, `$minimap`, `$shading`, `$normals` |
| SSMF | `$ssmf_normals`, `$ssmf_specular`, `$ssmf_splat_distr`, `$ssmf_splat_detail`, `$ssmf_splat_normals` (вариант `$ssmf_splat_normals:X`, X — цифра), `$ssmf_sky_refl`, `$ssmf_emission`, `$ssmf_parallax` |
| Info-текстуры | `$info`, `$extra`; суффикс через `:` или `_`, например `$info:los`, `$info:airlos`, `$info:height`, `$info:metal`, `$info:metalextraction`, `$info:path`, `$info:radar` (наличие и имя зависят от `IInfoTextureHandler`) |
| Map GBuffer | `$map_gbuffer_normtex`, `$map_gbuffer_difftex`, `$map_gbuffer_spectex`, `$map_gbuffer_emittex`, `$map_gbuffer_misctex`, `$map_gbuffer_zvaltex`; алиасы `$map_gb_nt/dt/st/et/mt/zt` |
| Model GBuffer | `$model_gbuffer_normtex`, `$model_gbuffer_difftex`, `$model_gbuffer_spectex`, `$model_gbuffer_emittex`, `$model_gbuffer_misctex`, `$model_gbuffer_zvaltex`; алиасы `$mdl_gb_nt/dt/st/et/mt/zt` |
| Шрифты | `$font`, `$smallfont`, `$fontsmall` |
| Атласы | `$explosions`, `$groundfx` (CEG), `$decals` (декали), `$icons`/`$icons0` (атлас 0), `$icons1` (атлас 1) |
| Опубликованные | `$pub:<name>` (`gl.PublishTexture`) |

Примечание: `$model_gbuffer_*` доступны только при включённом deferred model rendering/валидном GBuffer (`AllowDeferredModelRendering`); при `SceneTarget=direct` scene-текстуры могут быть 0. Для `$ssmf_*`/`$info`/`$extra` поддерживаются суффиксы, см. `ParseNamedSubTexture`.

## Файлы и qualifiers (`CNamedTextures`)

Строка без спецпрефикса (`!`, `*`, `%`, `#`, `$`) загружается через `CNamedTextures::GetInfo(image, true, persist, secondaryGLContext)` (общий разбор строк — `LuaOpenGLUtils::ParseTextureImage`). Если строка начинается с `:`, `NamedTextures::Load` разбирает модификаторы до следующего `:` и затем путь файла:

```text
:<flags>:<path/to/file>
```

| Флаг | Действие |
| --- | --- |
| `n` | nearest-фильтрация |
| `l` | linear-фильтрация без mipmaps |
| `a` | максимальная анизотропия (`globalRendering->maxTexAnisoLvl`) |
| `i` | инвертировать цвета |
| `g` | grayscale |
| `c` | wrap `GL_CLAMP_TO_EDGE` |
| `b` | border color (белый) |
| `m` | mipmap nearest (`GL_NEAREST_MIPMAP_NEAREST`/`GL_LINEAR_MIPMAP_NEAREST`) |
| `tR,G,B` | tint (три float через запятую) |
| `rW,H` | resize до W×H |

Пример: `gl.Texture(":nc:bitmaps/my_ui.png")` (nearest + clamp) или `gl.Texture(":a:unittextures/detail.dds")` (анизотропия). Модификаторы работают только в первом `:...:` блоке; путь может быть относительным в VFS. Для имён без префикса `CNamedTextures` кэширует текстуру по полной строке (включая qualifiers) и поддерживает `Reload()`/`Free()`.

## Ограничения

- Ссылки `%id:0/1` требуют, чтобы модель существовала и имела `textureType != 0`; для 3DO/dummy возвращается `false`.
- `!N` и `*N` действительны только в пределах создавшего их Lua handle; для меж-handle обмена используйте `gl.PublishTexture` (`$pub:`).
- `#id` поддерживает только `UnitDef` (не feature).
- Строка `^id` не поддерживается в 2026.11.11, несмотря на устаревшую статью движка.
- `gl.Texture`/`gl.CreateTexture`/материалы требуют валидного GL-контекста и (для многих операций) вызова внутри Draw call-in.

## Типичные ошибки

| Симптом | Причина | Как исправить |
| --- | --- | --- |
| `%id:0` возвращает пустую/чёрную текстуру | Модель не найдена, ещё не загружена или `textureType == 0` (3DO/dummy) | Убедиться, что модель S3O/glTF/Assimp загружена и текстуры валидны; для 3DO использовать `%0:0/1` |
| `!N` работает в одном виджете и не работает в другом | Ссылка действует только в своём Lua handle | Опубликовать через `gl.PublishTexture` и использовать `$pub:<name>` |
| `#id` не показывает feature | `#` поддерживает только UnitDef | Использовать иконку/спрайт для feature другим способом |
| `^123` не работает | Синтаксис удалён в 2025-06 | Использовать `$icons`/icon API |
| Qualifiers не применяются | Двоеточия/формат строки неверны; путь с `:`; не первый блок | Формат `:<flags>:<path>`, flags слитно (например `nc`) |
| `gl.Texture` молча ничего не рисует | Вызов вне draw call-in или неверный handle | Вызывать в `Draw*`; проверить handle/контекст |

## Связанные разделы

- [Атласы](texture-atlases.md)
- [S3O Texture Handler](s3o-texture-handler.md)
- [Лимиты и VRAM](limits-vram.md)
- [Материалы](../materials/index.md)
- [OpenGL API](../rendering/opengl-api.md)
- [Текстуры: обзор](index.md)

## Следующий шаг

Используйте ссылки в собственных экранных эффектах: [OpenGL API](../rendering/opengl-api.md).

??? info "Источники и проверка достоверности"
    - Разбор строк: `LuaOpenGLUtils.cpp:55-149` (`GetLuaMatTextureType`), `LuaOpenGLUtils.cpp:288-328` (`ParseUnitTexture`), `LuaOpenGLUtils.cpp:332-360` (`ParseNamedSubTexture`), `LuaOpenGLUtils.cpp:363-500` (`ParseTextureImage`), `LuaOpenGLUtils.cpp:418-438` (`#` buildpic).
    - Lua-текстуры: `LuaOpenGL.cpp:4352-4433`, `LuaTextures.h:75-90`, `LuaOpenGL.cpp:4950-4990`; атласы: `LuaAtlasTextures.h`.
    - Файлы/qualifiers: `NamedTextures.cpp:128-235`, `LuaOpenGLUtils.cpp:135-136, 404-427, 664-665`.
    - Статус `VERIFIED_SOURCE`; примеры — иллюстративные (`DOCUMENTED`).

    - Дополнительные ссылки на исходники (pinned):
      - [doc/site/content/changelogs/changelog-2025-06.markdown#L13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L13)
      - [rts/Lua/LuaOpenGL.cpp#L4352-L4433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4352-L4433)
      - [rts/Lua/LuaOpenGL.cpp#L4950-L4990](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4950-L4990)
      - [rts/Lua/LuaOpenGLUtils.cpp#L288-L328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L288-L328)
      - [rts/Lua/LuaOpenGLUtils.cpp#L332-L360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L332-L360)
      - [rts/Lua/LuaOpenGLUtils.cpp#L363-L500](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L363-L500)
      - [rts/Lua/LuaOpenGLUtils.cpp#L418-L438](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L418-L438)
      - [rts/Lua/LuaOpenGLUtils.cpp#L55-L149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L55-L149)
      - [rts/Lua/LuaTextures.h#L75-L90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTextures.h#L75-L90)
      - [rts/Rendering/Textures/NamedTextures.cpp#L128-L235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/NamedTextures.cpp#L128-L235)
