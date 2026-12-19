# Масштабирование, DPI и локализация

**Статус:** `VERIFIED_SOURCE` для геометрии/API и `RmlUi`-биндингов; `DOCUMENTED`/`PARTIAL` для формулы `ui_scale` из официальной статьи.

## Геометрия экрана и координаты

| API | Возвращает | Источник |
|---|---|---|
| `Spring.GetViewGeometry()` | `viewSizeX, viewSizeY, viewPosX, viewPosY` — область рендера игры в пикселях | [`LuaUnsyncedRead.cpp#L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946) |
| `Spring.GetWindowGeometry()` | `winSizeX, winSizeY, winPosX, winPosY`, рамки окна | [`LuaUnsyncedRead.cpp#L984`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L984) |
| `Spring.GetScreenGeometry(displayIndex?, queryUsable?)` | Размер/позиция экрана, рамки, опционально usable-area | [`LuaUnsyncedRead.cpp#L1037`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1037) |
| `gl.GetViewSizes()` | `x, y` текущего viewport OpenGL | [`LuaOpenGL.cpp#L1317`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1317) |

- Координаты мыши в call-in'ах и `Spring.GetMouseState()` — относительно viewport, начало сверху (`x - viewPosX`, `viewSizeY - y - 1`) ([`LuaUnsyncedRead.cpp#L4098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4098), [`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608)). OpenGL `gl` использует координаты снизу вверх; преобразование `y_gl = viewSizeY - y_mouse`.
- В legacy-виджетах обновляйте размеры в `ViewResize(vsx, vsy)`; в `LuaHandler` `ViewResize` получает `(vsx, vsy, viewGeometry)` (`specialCallinHandlers.lua`).
- Конфиг движка `GuiOpacity` управляет встроенным C++ UI, но «generally has no effect on LuaUI widgets» ([`inventory/engine-config.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L152)); масштабирование своих виджетов делайте сами.

## Масштабирование HUD (OpenGL)

Простейший подход — проектировать HUD в базовом разрешении (например, 1920×1080) и умножать координаты/размеры на `scale = math.min(vsx / 1920, vsy / 1080)`. Для `gl.Text`/`LuaFont` размер шрифта задавайте в пикселях с учётом масштаба:

```lua
local function GetUiScale(vsx, vsy)
    local s = math.min(vsx / 1920, vsy / 1080)
    return math.max(0.5, s)
end

function widget:DrawScreen()
    local vsx, vsy = Spring.GetViewGeometry()
    local s = GetUiScale(vsx, vsy)
    -- все размеры умножайте на s
    gl.Color(1, 1, 1, 1)
    gl.Text("Scaled HUD", 20 * s, vsy - 24 * s, math.floor(14 * s), "v")
end
```

## RmlUi: `dp_ratio` и `dp`

RmlUi поддерживает относительные единицы `dp` и `Context.dp_ratio` (density-independent pixel ratio); его можно менять на лету (`ctx.dp_ratio = value`) ([`Context.cpp#L582`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L582)). Официальная статья предлагает оборачивать `RmlUi.CreateContext` и вычислять отношение по `Spring.GetViewGeometry()` и пользовательской настройке `ui_scale`:

```lua
local oldCreateContext = RmlUi.CreateContext
RmlUi.CreateContext = function(name)
    local ctx = oldCreateContext(name)
    if ctx then
        local vsx, vsy = Spring.GetViewGeometry()
        local userScale = Spring.GetConfigFloat("ui_scale", 1.0)
        local resFactor = math.min(vsx / 1920, vsy / 1080)
        ctx.dp_ratio = math.floor(resFactor * userScale * 100) / 100
    end
    return ctx
end
```

**Статус:** формула взята из [`getting-started-with-rmlui.md#L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L60) (`DOCUMENTED`). Важно: `ui_scale` **не является встроенной переменной движка** в `2026.11.11` (в `inventory/engine-config.json` её нет; `Spring.GetConfigFloat("ui_scale", 1.0)` вернёт `1.0`, если игра/пользователь не задал ключ через `SetConfigFloat` или `springsettings.cfg`). Используйте собственное имя настройки или проверяйте `Spring.GetConfigParams()`; `PARTIAL`.

## Шрифты и цвета

- `gl.LoadFont(file, size, outlineWidth, outlineWeight)` — размер в пикселях; `LuaFont.size`/`height`/`lineheight` доступны как свойства ([`LuaFonts.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L100)).
- RmlUi: `RmlUi.LoadFontFace(path, fallback?, weight?, faceIndex?)`; используйте `dp` для размеров, `rgba(r,g,b,a)` с alpha 0..255.
- Встроенные настройки шрифтов движка (`FontFile`, `FontSize`, `SmallFontFile`, `SmallFontSize`, `FontOutlineWidth/Weight`) влияют на C++ HUD/меню, но **не** на LuaUI-виджеты и RmlUi (кроме шрифтов, которые вы сами загружаете) ([`docs/configuration/engine-config.md`](../configuration/engine-config.md)).

## Локализация

1. **Lua-таблицы (надёжный способ для любых виджетов):**
   ```lua
   local L = {
       en = { title = "Resources", metal = "Metal" },
       ru = { title = "Ресурсы", metal = "Металл" },
   }
   local function GetLang()
       local lang = Spring.GetConfigString("Language", "en")
       return L[lang] or L.en
   end
   local t = GetLang()
   ```
   `Language` — не встроенная конфиг-переменная движка (`inventory/engine-config.json`), но `cont/LuaUI/layout.lua` читает её через `Spring.GetConfigString('Language', 'fr')` для `L10N/commands_<lang>.lua` ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)). Вы можете хранить язык под этим ключом через `Spring.SetConfigString("Language", "ru")` (`VERIFIED_SOURCE` для API, `PARTIAL` для наличия GUI-настройки в движке).
2. **RmlUi:** храните локализованные строки в data model (`labels.title = t.title`) и выводите `{{labels.title}}`; это использует стандартный data binding (`VERIFIED_SOURCE`). Дополнительно есть `RmlUi.AddTranslationString(key, translation)`/`ClearTranslations()`: таблица переводов используется `RmlSystemInterface::TranslateString` для точного совпадения строк ([`Global.cpp#L249`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249), [`RmlUi_SystemInterface.cpp#L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_SystemInterface.cpp#L57)); как именно RmlUi вызывает перевод для текстовых узлов — внутренняя логика submodule (`PARTIAL`), поэтому для гарантированного результата используйте data model.
3. **Команды:** `layout.lua` подгружает `L10N/commands_<Language>.lua` и применяет переводы к tooltip/name/params команд ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)). Формат файла: таблица `[cmdID] = { name = ..., desc = ..., params = {...} }` (видно из использования `translations[cmd.id]` в `layout.lua#L160`).
4. **Кириллица/Unicode:** Lua-строки — байтовые; используйте UTF-8 файлы. Для шрифтов движка есть настройки FontConfig (`UseFontConfigLib`, `FontConfigSearchAttributes`), для RmlUi — fallback-шрифты (`LoadFontFace(..., true)`).

## Ссылки

- [rmlui.md](rmlui.md) · [hud.md](hud.md) · [../configuration/engine-config.md](../configuration/engine-config.md)
- [`doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L60) (`DOCUMENTED`)
