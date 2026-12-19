# Текстуры

**Статус:** `VERIFIED_SOURCE` по исходникам `2026.11.11`; отдельные форматы DevIL — `PARTIAL`.

Текстуры в Recoil загружаются через `CBitmap` (`Bitmap.cpp`), DevIL (OpenIL) для растровых форматов и собственный `nv_dds` для `.dds`. Поверх текстов работают:

- `S3OTextureHandler` — две текстуры моделей S3O/ASS (диффуз + team-color маска / glow+reflectivity+opacity);
- `C3DOTextureHandler` — 3DO-атлас;
- `CTextureAtlas` / `CTextureRenderAtlas` — атласы для Lua, CEG, декораций;
- `CNamedTextures` — именованные/специальные текстуры и файлы с qualifiers;
- Lua `gl.CreateTexture`, `gl.CreateTextureAtlas`, `gl.RenderToTexture`, FBO/RBO, `LuaTextures`.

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

## Быстрый старт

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

Источник API: [LuaOpenGL.cpp:4297-4433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L4297-L4433), сгенерированный справочник — [docs/lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md) и соседние `gl-*.md`.

## Связанные разделы

- [Материалы](../materials/index.md)
- [Рендеринг](../rendering/index.md)
- [Модели](../models/index.md)
