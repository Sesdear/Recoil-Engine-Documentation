# Текстурные атласы

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` по `TextureAtlas.*`, `LuaAtlasTextures.*`, `LuaOpenGL.cpp`, `ProjectileDrawer.cpp`, `GroundDecalHandler.cpp`.

Страница описывает, как в Recoil устроены атласы текстур: класс `CTextureAtlas`, Lua API для собственных атласов, встроенные атласы движка (CEG, иконки, декали, 3DO) и их ограничения.

## Что это такое и зачем

**Атлас** — одна большая текстура (или массив текстур при нескольких страницах), в которую упаковано много маленьких изображений. Вместо сотни отдельных GL-текстур движок и Lua-код используют один атлас и координаты подобластей `(x1,x2,y1,y2,pageNum)`. Это уменьшает число переключений состояния и позволяет рисовать много эффектов/иконок пакетно.

Типичные применения:

- спрайты взрывов и частиц (`$explosions`, `$groundfx`);
- иконки юнитов (`$icons`, `$icons0`, `$icons1`);
- декали и шрамы (`$decals`);
- собственный UI-атлас, собранный из Lua-текстур в рантайме.

## Собственный атлас через Lua

```lua
local atlas = gl.CreateTextureAtlas(512, 512, 1) -- quadtree
local a = gl.CreateTexture(64, 64, { format = GL.RGBA8 })
local b = gl.CreateTexture(64, 64, { format = GL.RGBA8 })
-- ... заполнить a/b через gl.RenderToTexture ...
gl.AddAtlasTexture(atlas, a, "logo")
gl.AddAtlasTexture(atlas, b, "button")
if not gl.FinalizeTextureAtlas(atlas) then
    Spring.Echo("atlas allocation failed")
    return
end
local x1, x2, y1, y2, pageNum = gl.GetAtlasTexture(atlas, "logo")
gl.Texture(atlas)
```

Атлас должен заполняться **внутри Draw call-in** (как и прочие GL-вызовы; `CheckDrawingEnabled`). После `FinalizeTextureAtlas` имя атласа (`"*N"`) используется как ссылка на текстуру: `gl.Texture("*0")` или `texunit0 = "*0"` в Lua-материале; тип `LUATEX_LUATEXTUREATLAS`.

## Lua API атласов

| Функция | Описание |
| --- | --- |
| `gl.CreateTextureAtlas(xsize, ysize, allocType?)` | создаёт атлас; `xsize/ysize >= 256` и `<= MaxTextureAtlasSizeX/Y` (иначе Lua error); `allocType` clamp в `[0,2]` (`0 LEGACY`, `1 QUADTREE`, `2 ROW`), MP-режимы через Lua недоступны; возвращает имя `"*<N>"` |
| `gl.FinalizeTextureAtlas(texName)` | упаковывает и создаёт GL-текстуру; возвращает `boolean` результат |
| `gl.AddAtlasTexture(texName, luaTexOrRef, subAtlasTexName?)` | читает 2D `GL_TEXTURE_2D`-текстуру через `glGetTexImage(..., GL_RGBA, GL_UNSIGNED_BYTE)` и добавляет в атлас; источник может быть Lua-текстурой (`!N`) или другой ссылкой; имя по умолчанию — исходная строка; **до `FinalizeTextureAtlas`** |
| `gl.GetAtlasTexture(texName, subAtlasTexName)` | возвращает **5** значений: `x1, x2, y1, y2, pageNum` (в сгенерированной документации может быть указано 4 — фактически C++ возвращает 5) |
| `gl.DeleteTextureAtlas(texName)` | удаляет атлас (имя должно начинаться с `*`) |
| `gl.GetEngineAtlasTextures("$explosions"\|"$groundfx")` | таблица `name → {x1,x2,y1,y2}` для встроенных атласов; другие имена — Lua error |

## Встроенные атласы движка

### CEG / ProjectileDrawer: `$explosions` и `$groundfx`

`CProjectileDrawer::Init`:

- `textureAtlas` (`ExplosFXAtlas`, reference `$explosions`) и `groundFXAtlas` (`GroundFXAtlas`, reference `$groundfx`) создаются как `CTextureAtlas(ATLAS_ALLOC_MP_LEGACY, 0, 0, ..., reloadable=true)`; `SetMaxTexLevel(4)`; размеры ограничены `MaxTextureAtlasSizeX/Y` и `maxTextureSize`; при нехватке места — ошибка в лог «Could not finalize ... atlas».
- Источники имён:
  - `gamedata/resources.lua` → `graphics.projectileTextures`, `graphics.smoke`, `graphics.groundfx`;
  - `gamedata/resources_map.lua` → `graphics.projectileTextures`/`groundfx` (не может перезаписать заблокированные имена из resources.lua);
  - плюс встроенные дефолты (`flare`, `explo`, `explofade`, `heatcloud`, `laserend`, `laserfalloff`, `randdots`, `smoketrail`, `wake`, `perlintex`, `flame`, `ismoke00..`, `groundflash`, `groundring`, `seismic`, `circularthingy` и др.); файлы грузятся из `bitmaps/`.
- Приоритет: сначала `resources.lua`, затем `resources_map.lua`; имена `blockedTexNames` защищены от переопределения картой.
- Ссылки на эти текстуры в Lua: `$explosions`, `$groundfx`; за координатами — `gl.GetEngineAtlasTextures`; в шейдерах используется `GL_TEXTURE_2D_ARRAY` при нескольких страницах (`USE_TEXTURE_ARRAY`).
- `groundFXAtlas` содержит `groundflash`, `groundring`, `seismic`; `textureAtlas` — остальные эффекты и `ismokeNN`.

### Иконки: `$icons`, `$icons0`, `$icons1`

`IconHandler` строит до двух атласов иконок (`iconHandler.GetAtlasTextureID(0/1)`, размеры `GetAtlasSize`); ссылки `$icons`/`$icons0` → атлас 0, `$icons1` → атлас 1. Управление иконками: `Spring.AddUnitIcon`, `FreeUnitIcon`, `SetUnitIcon`, `SetUnitIconDraw`, `SetUnitDefIcon`; отрисовка `gl.DrawMiniMapIcons` (changelog 2026-09). `gl.GetEngineAtlasTextures` поддерживает только `$explosions` и `$groundfx`, не `$icons`.

### Декали: `$decals` и `CTextureRenderAtlas`

Декали используют не `CTextureAtlas`, а `CTextureRenderAtlas`:

- `CTextureRenderAtlas` хранит уникальные под-текстуры (в т. ч. повторно используемые между разными именами), рендерит атлас через шейдер (`#version 130`) в FBO, поддерживает `glInternalType` (например, RGBA16F для glow), allocator-типы 0..5, до 16 страниц; методы `AddTexFromFile`, `AddTexFromBitmap`, `AddTex`, `GetTexture`, `GetAllFileNames`, `GetTexID()`, `GetTexTarget()`, `Finalize()`.
- Декали ссылаются на текстуру `$decals` (`LUATEX_DECALS_ATLAS`, `groundDecals->GetTexID()`); детали формата и API — [rendering/particles-decals.md](../rendering/particles-decals.md).
- `GroundDecalHandler` регистрирует текстуры из `resources.lua` (`graphics.decals`, `graphics.scars`), `unitDefs/featureDefs` (`decalDef`), `bitmaps/tracks/`; нормали ищутся по правилу `<basename>_normal<ext>`; пользовательские декали из `graphics.decals` получают имена `maindecal_<i>`/`normdecal_<i>`, доступные через `Spring.GetGroundDecalTextures`.

### 3DO-атлас

`C3DOTextureHandler` создаёт отдельный атлас (не через Lua API) из `unittextures/tatex/*.tga|*.bmp` и палитры `palette.pal` в две текстуры `atlas3do1`/`atlas3do2` (те же каналы, что у S3O: tex1 diffuse/team mask, tex2 reflectivity/glow). В Lua 3DO-текстуры адресуются `$units`/`$units1`/`$units2` или `%0:0`/`%0:1`.

## `CTextureAtlas`: детали

- Единственный тип пикселей `RGBA32`; `GetBPP = 32`.
- Аллокаторы (`AllocatorType`): `0 LEGACY`, `1 QUADTREE`, `2 ROW`, `3 MP_LEGACY`, `4 MP_QUADTREE`, `5 MP_ROW`. MP-варианты — `MultiPageAtlasAlloc<...>` с максимумом `16` страниц; при `numPages > 1` создаётся `GL::Texture2DArray`, иначе `GL::Texture2D` (`GL_RGBA8`, `linearMipMapFilter=true`, `wrapMirror=false`).
- Размеры: если `atlasSizeX/Y == 0`, берутся `MaxTextureAtlasSizeX/Y` (default 4096, min 512, max 32768), затем оба значения ограничиваются `globalRendering->maxTextureSize`. Внимание: максимальный размер может дать атлас до 32768² (комментарий в коде: до 4 ГБ).
- `AddTex(name, w, h, RGBA32)`, `AddTexFromMem(...)`, `AddTexFromFile(name, file)`:
  - `AddTexFromFile` загружает `CBitmap`; при ошибке — 2×2 dummy и предупреждение; **если `bitmap.channels != 4 || bitmap.compressed` → `content_error`** (сжатый DDS в этот атлас не кладётся);
  - дубликаты файлов по нижнему регистру переиспользуют одну область (новое имя добавляется как алиас).
- `Finalize()` вызывает аллокатор, заполняет страницы (промежутки — прозрачный чёрный, чтобы linear-фильтрация не давала швов), записывает `textures[name] = AtlasedTexture` с UV (`x1,x2,y1,y2`, `pageNum`), создаёт GL-текстуру, генерирует mipmaps; при `debug` сохраняет PNG-страницы.
- `GetTexture(name)` возвращает `AtlasedTexture`; `GetTextureWithBackup(name, backupName)` fallback; `GetTexID()`, `GetTexTarget()` (`GL_TEXTURE_2D_ARRAY` если страниц > 1), `GetNumPages()`, `GetSize()`.
- `ReloadTextures()`/`DumpTexture()` доступны для отладки/перезагрузки.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `gl.CreateTextureAtlas` кидает Lua error | Размер < 256 или > `MaxTextureAtlasSizeX/Y` | Использовать размер в допустимых пределах |
| `gl.AddAtlasTexture`/`FinalizeTextureAtlas` падает или пустой | Вызов после `Finalize` или вне draw call-in | Добавлять текстуры до финализации; вызывать в Draw |
| `gl.GetAtlasTexture` вернул не 4 значения | Фактически возвращается 5 значений (включая `pageNum`) | Принимать 5 переменных |
| Картинка в атласе с швами | Чёрные промежутки/неполная страница или некорректный UV | Проверить размеры/аллокатор; использовать `GetAtlasTexture` |
| Сжатый DDS не вставляется в атлас | `CTextureAtlas` требует несжатый bitmap 4 канала | Конвертировать исходник в PNG/TGA/BMP |
| `gl.GetEngineAtlasTextures("$icons")` кидает ошибку | Поддерживаются только `$explosions` и `$groundfx` | Для иконок использовать icon API/`$icons` как ссылку |
| Атлас занимает много памяти | 4096²/8192² RGBA8 с mipmaps | Уменьшить размер/количество страниц; см. [limits-vram](limits-vram.md) |

## Связанные разделы

- [Ссылочные строки текстур](texture-reference-strings.md)
- [Лимиты и VRAM](limits-vram.md)
- [Частицы и декали](../rendering/particles-decals.md)
- [Форматы файлов](formats.md)
- [Текстуры: обзор](index.md)

## Следующий шаг

Изучите, как ссылаться на текстуры и атласы из Lua: [Ссылочные строки текстур](texture-reference-strings.md).

??? note "Внутреннее устройство движка (C++)"
    Поля/подписи и исходные детали реализации:

    - `CTextureAtlas` (`rts/Rendering/Textures/TextureAtlas.h`, `TextureAtlas.cpp`): `ATLAS_ALLOC_*`, `MultiPageAtlasAlloc`, `AddTexFromFile` (`TextureAtlas.cpp:148-167`), `Finalize`, `GetTextureWithBackup`.
    - Lua-реализация: `LuaAtlasTextures.cpp`, `LuaOpenGL.cpp:5407-5606`, `LuaOpenGLUtils.cpp:388-427`.
    - CEG-атласы: `ProjectileDrawer.cpp:197-360`.
    - Декали: `TextureRenderAtlas.h/.cpp`, `GroundDecalHandler.cpp`.
    - Иконки: `IconHandler`, `LuaOpenGLUtils.cpp:135-136, 664-665`.

??? info "Источники и проверка достоверности"
    - [TextureAtlas.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.h), [TextureAtlas.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp), [TextureAtlas.cpp:148-167](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L148-L167), [TextureAtlas.cpp:25-26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureAtlas.cpp#L25-L26).
    - [LuaAtlasTextures.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAtlasTextures.cpp), [LuaOpenGL.cpp:5407-5606](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L5407-L5606), [LuaOpenGL.cpp:5550-5555](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L5550-L5555), [LuaOpenGLUtils.cpp:388-410](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L388-L410).
    - [ProjectileDrawer.cpp:197-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L197-L360), [TextureRenderAtlas.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureRenderAtlas.h), [TextureRenderAtlas.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/TextureRenderAtlas.cpp).
    - [3DOTextureHandler.cpp:40-163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/3DOTextureHandler.cpp#L40-L163), [LuaAtlasTextures.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAtlasTextures.h).
    - Статус `VERIFIED_SOURCE`.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaOpenGLUtils.cpp#L135-L136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L135-L136)
      - [rts/Lua/LuaOpenGLUtils.cpp#L404-L427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGLUtils.cpp#L404-L427)
