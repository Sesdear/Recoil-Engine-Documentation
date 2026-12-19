<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# LuaFont — LuaFont:Begin — LuaFont:WrapText

Страниц в группе: 1; функций на странице: 11.

---

### `LuaFont:Begin` {#fn-luafont-begin}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:Begin(userDefinedBlending: boolean?) -> nil
```

Begin a block of font commands.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `userDefinedBlending` | `boolean?` | нет | — | When `true` doesn't set the gl.BlendFunc automatically. Defaults to `false`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:399](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L399)

**См. также:** `gl.BlendFunc`, `gl.BlendFuncSeparate`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:End` {#fn-luafont-end}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:End() -> nil
```

Ends a font command block started with `LuaFont:Begin`.

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:424](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L424)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:GetTextHeight` {#fn-luafont-gettextheight}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:GetTextHeight(text: string) -> number height, number descender, integer lines
```

Returns layout metrics for a string: total height, descender depth, and line count.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `height` |  |
| `number` | `descender` |  |
| `integer` | `lines` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:513](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L513)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:GetTextWidth` {#fn-luafont-gettextwidth}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:GetTextWidth(text: string) -> number width
```

Returns the horizontal extent of a string for this font at its current size.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `width` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:497](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L497)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:Print` {#fn-luafont-print}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:Print(text: string, x: number, y: number, size: number?, options: string?) -> nil
```

Draws text in screen space at the given position.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |
| 2 | `x` | `number` | да | — |  |
| 3 | `y` | `number` | да | — |  |
| 4 | `size` | `number?` | нет | — | Defaults to the font's point size. |
| 5 | `options` | `string?` | нет | — | Flag characters for alignment, outline, shadow, scaling, etc. (e.g. `"co"` for center and outline). |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L278)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:PrintWorld` {#fn-luafont-printworld}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:PrintWorld(text: string, x: number, y: number, z: number, size: number?, options: string?) -> nil
```

Draws text in world space at the given position.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |
| 2 | `x` | `number` | да | — |  |
| 3 | `y` | `number` | да | — |  |
| 4 | `z` | `number` | да | — |  |
| 5 | `size` | `number?` | нет | — | Defaults to the font's point size. |
| 6 | `options` | `string?` | нет | — | Flag characters for alignment, outline, shadow, scaling, etc. (e.g. `"co"` for center and outline). |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:335](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L335)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:SetAutoOutlineColor` {#fn-luafont-setautooutlinecolor}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:SetAutoOutlineColor(enabled: boolean) -> nil
```

When enabled, outline color is derived automatically instead of using `SetOutlineColor`.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `enabled` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:587](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L587)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:SetOutlineColor` {#fn-luafont-setoutlinecolor}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:SetOutlineColor(color: table) -> nil
```

Sets the RGBA color used for text outline when outline rendering is enabled.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `color` | `table` | да | — | Four-component RGBA array (`{r, g, b, a}`), or pass `r`, `g`, `b`, and optional `a` as separate numbers (requires at least three numeric components after the font). |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L579)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:SetTextColor` {#fn-luafont-settextcolor}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:SetTextColor(color: table) -> nil
```

Sets the RGBA color used when drawing text (fill).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `color` | `table` | да | — | Four-component RGBA array (`{r, g, b, a}`), or pass `r`, `g`, `b`, and optional `a` as separate numbers (requires at least three numeric components after the font). |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:572](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L572)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:SubmitBuffered` {#fn-luafont-submitbuffered}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:SubmitBuffered(noBillboarding: boolean?, userDefinedBlending: boolean?) -> nil
```

Draws text printed with the `buffered` option.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `noBillboarding` | `boolean?` | нет | — | When `false` sets 3d billboard mode. Defaults to `true`. |
| 2 | `userDefinedBlending` | `boolean?` | нет | — | When `true` doesn't set the gl.BlendFunc automatically. Defaults to `false`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:437](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L437)

**См. также:** `gl.BlendFunc`, `gl.BlendFuncSeparate`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `LuaFont:WrapText` {#fn-luafont-wraptext}

**метод** · **VERIFIED_SOURCE**

```lua
LuaFont:WrapText(text: string, maxWidth: number, maxHeight: number?, size: number?) -> string wrappedText, integer lineCount
```

Wraps text to fit within a maximum width (and optional max height), in-place.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |
| 2 | `maxWidth` | `number` | да | — |  |
| 3 | `maxHeight` | `number?` | нет | — | Defaults to an engine-defined maximum height. |
| 4 | `size` | `number?` | нет | — | Defaults to the font's point size. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `wrappedText` |  |
| `integer` | `lineCount` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaFonts.cpp:466](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L466)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
