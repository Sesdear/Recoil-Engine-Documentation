# Шейдеры, шрифты и RmlUi-ресурсы

Форматы загрузки графических ресурсов Recoil Engine 2026.11.11: GLSL-шейдеры,
FreeType-шрифты и RML/RCSS/SVG для RmlUi. См. также
[../shaders/index.md](../shaders/index.md),
[../user-interface/rmlui.md](../user-interface/rmlui.md).

## GLSL-шейдеры

- `IShaderObject::GetShaderSource(fileName)`:
  - если строка содержит `"void main()"`, она считается исходником шейдера;
  - иначе читается файл `"shaders/" + fileName` через `CFileHandler`
    (VFS); если не найден — лог `[GetShaderSource] file not found "shaders/..."`.
  [`Shader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L120-L160).
- При компиляции `#version` извлекается из исходника и из definitions и
  ставится первой строкой; затем идут `// SHADER FLAGS` и `// SHADER SOURCE`
  с `#line 1` ([`Shader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L165-L230)).
- Расширение файла не проверяется: стандартные ресурсы используют `.glsl`
  (например, `shaders/GLSL/...`), но загрузчик принимает любое имя,
  переданное в `Shader::Load`/`CreateShaderObject`. `inventory/file-formats.json`
  указывает `.glsl` как фактический формат.
- `UseShaderCache` (bool, default 1) включает кэширование скомпилированных
  шейдеров ([`Shader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/Shader.cpp#L40)).
  `ShaderHandler` управляет кэшем и перезагрузкой; `/reloadshaders` —
  unsynced-команда (см. [`commands-unsynced.md`](../configuration/commands-unsynced.md)).
- Lua может создавать/использовать шейдеры через `gl.CreateShader`/
  `gl.ShaderSource`/`gl.CreateProgram` и т.п. (см.
  [../lua-api/index.md](../lua-api/index.md) и
  [`LuaShaderContainer.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Shaders/LuaShaderContainer.cpp)).
  С 2025.06 `gl.UnitGL4`, `gl.FeatureGL4`, `gl.FeatureShapeGL4`,
  `gl.UnitShapeGL4` удалены.
- Движок загружает и Lua-обёртки шейдеров: например, с 2025.06
  `shaders/GLSL/groundDecals.lua` возвращает `{ vertex = "path", fragment =
  "path" }` вместо прямых файлов `GroundDecalsFragProg.glsl`/`VertProg.glsl`
  ([`changelog-2025-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L160-L165)).

## Шрифты (TTF/OTF, FreeType)

- Загрузка: `CglFont::LoadFont` → `CFontTexture` → FreeType
  (`FT_Init_FreeType`, `FT_New_Memory_Face`, `FT_Set_Pixel_Sizes`,
  `FT_Select_Charmap(..., FT_ENCODING_UNICODE)`). Файл читается через
  `CFileHandler` из VFS; если путь не начинается с `fonts/`, дополнительно
  проверяется `fonts/<name>`. `LoadFontFace` бросает
  `content_error("Couldn't find font '<file>'")`, ошибки FreeType —
  `FT_New_Face failed: ...` / `FT_Set_Pixel_Sizes failed: ...`
  ([`CFontTexture.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Fonts/CFontTexture.cpp#L379-L465)).
- Форматы: FreeType поддерживает TrueType/OpenType (`.ttf`, `.otf`) и
  коллекции; стандартный шрифт — `fonts/FreeSansBold.otf` (config `FontFile`
  и `SmallFontFile`, `FontSize=23`, `SmallFontSize=14`, outline-параметры)
  ([`glFont.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Fonts/glFont.cpp#L25-L93)).
- **Fontconfig** (опционально): `UseFontConfigLib` (1), `UseFontConfigSystemFonts`
  (1), `FontConfigSearchAttributes` (1; nontrivial performance cost),
  `FontConfigApplySubstitutions` (1; `[EXPERIMENTAL]`), `MaxFontTries` (5),
  `MaxPinnedFonts` (10)
  ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L115-L120)).
  Флаг `--gen-fontconfig` генерирует базу fontconfig и завершает работу
  ([`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L499-L513)).
- **Fallback-шрифты из Lua:** `Spring.AddFallbackFont(path)` и
  `Spring.ClearFallbackFonts()` (добавлены в 2025.01), callin
  `wupget:FontsChanged()`; см. changelog и справочник Lua API.
- `AllowColorFonts` (bool, default 0) — экспериментальная поддержка цветных
  шрифтов ([`glFont.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Fonts/glFont.cpp#L34)).
- Формат файла шрифта не ограничивается расширением в коде — важен формат,
  который понимает FreeType; `inventory/file-formats.json` фиксирует `.ttf`/`.otf`
  как типовые.

## RmlUi: RML, RCSS, SVG

- RmlUi-документы и стили (`.rml`, `.rcss`) загружаются через
  `VFSFileInterface`: файл открывается `CFileHandler(path, SPRING_VFS_RAW_FIRST)`
  (loose-файл, затем игра/карта/base) ([`RmlUi_VFSFileInterface.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_VFSFileInterface.cpp#L15-L35)).
  Расширения интерфейсом не проверяются; RmlUi загружает документы через
  `Context::LoadDocument(document, widget)` (Lua API RmlUi v1; см.
  [../user-interface/rmlui.md](../user-interface/rmlui.md) и
  [`Context.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L407-L425)).
- **SVG:** RmlUi SVG plugin (`rts/Rml/SVG/SVGPlugin.cpp`) использует
  `lunasvg` (`ElementSVG` загружает данные через VFS/lunasvg
  `Document::loadFromData`/`renderToBitmap`)
  ([`ElementSVG.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SVG/ElementSVG.cpp#L130-L195)).
  Статус SVG — `PARTIAL` (зависит от сборки lunasvg/RmlUi и контекста
  использования; как обычная текстура для моделей не используется).
- RmlUi версия: в 2026.06 обновлена с 6.0 до 6.2; API помечен версией
  `Engine.FeatureSupport.rmlUiApiVersion = 1` (может меняться) — см.
  [`changelog-2026-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown) и
  [`LuaConstEngine.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L49-L83).

## Связанные разделы

- [index.md](index.md), [textures.md](textures.md)
- [../shaders/index.md](../shaders/index.md), [../user-interface/rmlui.md](../user-interface/rmlui.md)
- [../configuration/springsettings.md](../configuration/springsettings.md)

## Источники

`rts/Rendering/Shaders/Shader.cpp`, `ShaderHandler.cpp`,
`rts/Rendering/Fonts/glFont.cpp`, `CFontTexture.cpp`,
`rts/Rml/Backends/RmlUi_VFSFileInterface.cpp`, `rts/Rml/SVG/ElementSVG.cpp`,
`rts/System/SpringApp.cpp`, `doc/site/content/changelogs/*`.
