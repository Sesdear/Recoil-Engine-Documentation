# Масштабирование, DPI и локализация

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для геометрии/API и `RmlUi`-биндингов; `DOCUMENTED`/`PARTIAL` для формулы `ui_scale` из официальной статьи.

Страница объясняет, как получить размеры экрана/области вида в LuaUI, как масштабировать `gl`-HUD и RmlUi под разные разрешения и DPI, как локализовать подписи и почему координаты LuaUI и RmlUi различаются.

## Геометрия экрана и координаты

| API | Возвращает | Источник |
|---|---|---|
| `Spring.GetViewGeometry()` | `viewSizeX, viewSizeY, viewPosX, viewPosY` — область рендера игры в пикселях | [`LuaUnsyncedRead.cpp#L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946) |
| `Spring.GetWindowGeometry()` | `winSizeX, winSizeY, winPosX, winPosY`, рамки окна | [`LuaUnsyncedRead.cpp#L984`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L984) |
| `Spring.GetScreenGeometry(displayIndex?, queryUsable?)` | Размер/позиция экрана, рамки, опционально usable-area | [`LuaUnsyncedRead.cpp#L1037`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1037) |
| `gl.GetViewSizes()` | `x, y` текущего viewport OpenGL | [`LuaOpenGL.cpp#L1317`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1317) |

- **Координаты LuaUI:** call-in'ы мыши (`MousePress`, `MouseMove`, `MouseRelease`, `IsAbove`, `GetTooltip`) и `Spring.GetMouseState()` возвращают координаты относительно viewport с началом в **левом нижнем углу** (`x = mouse.x - viewPosX`, `y = viewSizeY - mouse.y - 1`) — в той же системе, что и `gl` ([`LuaUnsyncedRead.cpp#L4098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4098), [`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608)).
  - Преобразование `y_gl = viewSizeY - y_mouse` для LuaUI **не нужно**.
  - События RmlUi/SDL используют оконные координаты с началом в левом верхнем углу; не смешивайте их с LuaUI-координатами.
- В legacy-виджетах обновляйте размеры в `ViewResize(vsx, vsy)`; в `LuaHandler` `ViewResize` получает `(vsx, vsy, viewGeometry)` (`specialCallinHandlers.lua`).
- Конфиг движка `GuiOpacity` управляет встроенным C++ UI, но «generally has no effect on LuaUI widgets»; масштабирование своих виджетов делайте сами.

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

Для нескольких разрешений с разным соотношением сторон учитывайте `viewPosX/viewPosY` (например, при чёрных полях или dual-screen).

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

**Статус:** формула взята из [`getting-started-with-rmlui.md#L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L60) (`DOCUMENTED`). Важно: `ui_scale` **не является встроенной переменной движка** в `2026.11.11` (в `inventory/engine-config.json` её нет; `Spring.GetConfigFloat("ui_scale", 1.0)` вернёт `1.0`, если игра/пользователь не задал ключ через `SetConfigFloat` или `springsettings.cfg`). Используйте собственное имя настройки или проверяйте `Spring.GetConfigParams()` (`PARTIAL`).

## Шрифты и цвета

- `gl.LoadFont(file, size, outlineWidth, outlineWeight)` — размер в пикселях; `LuaFont.size`/`height`/`lineheight` доступны как свойства ([`LuaFonts.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L100)).
- RmlUi: `RmlUi.LoadFontFace(path, fallback?, weight?, faceIndex?)`; используйте `dp` для размеров, `rgba(r,g,b,a)` с alpha `0..255`.
- Встроенные настройки шрифтов движка (`FontFile`, `FontSize`, `SmallFontFile`, `SmallFontSize`, `FontOutlineWidth/Weight`) влияют на C++ HUD/меню, но **не** на LuaUI-виджеты и RmlUi (кроме шрифтов, которые вы загружаете сами) (см. [../configuration/engine-config.md](../configuration/engine-config.md)).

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
2. **RmlUi:** храните локализованные строки в data model (`labels.title = t.title`) и выводите `{{labels.title}}`; это использует стандартный data binding (`VERIFIED_SOURCE`).
   - Дополнительно есть `RmlUi.AddTranslationString(key, translation)`/`ClearTranslations()`: таблица переводов используется `RmlSystemInterface::TranslateString` для точного совпадения строк ([`Global.cpp#L249`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L249), [`RmlUi_SystemInterface.cpp#L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_SystemInterface.cpp#L57)).
   - Как именно RmlUi вызывает перевод для текстовых узлов — внутренняя логика submodule (`PARTIAL`), поэтому для гарантированного результата используйте data model.
3. **Команды:** `layout.lua` подгружает `L10N/commands_<Language>.lua` и применяет переводы к tooltip/name/params команд ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)). Формат файла: таблица `[cmdID] = { name = ..., desc = ..., params = {...} }` (видно из использования `translations[cmd.id]` в `layout.lua`).
4. **Кириллица/Unicode:** Lua-строки байтовые; используйте UTF-8-файлы. Для шрифтов движка есть настройки FontConfig (`UseFontConfigLib`, `FontConfigSearchAttributes`), для RmlUi — fallback-шрифты (`LoadFontFace(..., true)`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| HUD смещён/отзеркален по `y` | К LuaUI-координатам мыши применён пересчёт `vsy - y` | LuaUI-мышь и `gl` уже в GL-координатах (начало снизу); пересчёт нужен только для RmlUi/оконных координат |
| Виджет не реагирует на изменение размера окна | Размеры закэшированы и не обновляются | Обновляйте `vsx/vsy` в `ViewResize` или берите `Spring.GetViewGeometry()`/аргументы `DrawScreen` |
| `ui_scale` не действует | Ключа нет в конфиге движка | Задайте своё значение через `Spring.SetConfigFloat("ui_scale", 1.0)` или используйте другое имя настройки |
| Текст обрезается при большом DPI | Размер шрифта не масштабируется | Умножайте размер `gl.LoadFont`/`gl.Text` на `GetUiScale`, для RmlUi используйте `dp`/`dp_ratio` |
| RmlUi-элементы слишком мелкие/крупные | `dp_ratio` не установлен или установлен после создания контекста | Устанавливайте `ctx.dp_ratio` сразу при создании контекста |
| Переводы не применяются в RmlUi | RmlUi не находит точного совпадения строки в таблице переводов | Используйте data model с локализованными полями или точно совпадающие ключи |
| `Language` не сохраняется между запусками | `SetConfigString` вызван с `useOverlay=true` | Проверьте третий аргумент; по умолчанию `false` — значение сохраняется в конфиг |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `LuaUnsyncedRead::GetViewGeometry` возвращает `globalRendering->viewSizeX/viewSizeY/viewPosX/viewPosY`; `GetWindowGeometry` пересчитывает `winPosY` от нижнего края экрана; `GetScreenGeometry` возвращает параметры дисплея ([`LuaUnsyncedRead.cpp#L946`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L946), [`LuaUnsyncedRead.cpp#L984`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L984), [`LuaUnsyncedRead.cpp#L1037`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1037)).
    - `CLuaHandle::MousePress`/`MouseMove`/`IsAbove`/`GetTooltip` преобразуют оконные координаты в `(x - viewPosX, viewSizeY - y - 1)`; `Spring.GetMouseState` делает то же для `mouse->lastx/lasty` ([`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608), [`LuaUnsyncedRead.cpp#L4098`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4098)).
    - `LuaVFS`/shader/UI конфиг: `GuiOpacity` объявлен в `rts/Game/Game.cpp` с описанием, что он «generally has no effect on LuaUI widgets»; `Context.dp_ratio` — `sol::property` к `Get/SetDensityIndependentPixelRatio` ([`Game.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L152), [`Context.cpp#L584`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L584)).
    - `CglFont::LoadFont` принимает `size`, `outlineWidth`, `outlineWeight` и возвращает `CglFont`; `GetSize/GetHeight/GetLineHeight` доступны через метатаблицу (`LuaFonts.cpp#L100`, [`LuaFonts.cpp#L195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L195)).
    - `layout.lua` читает `Spring.GetConfigString('Language', 'fr')` и пытается `VFS.Include('L10N/commands_' .. langSuffix .. '.lua')` через `pcall` ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)).
    - `RmlSystemInterface::TranslateString` проверяет `translationTable->exists(input)` и возвращает `1` при точном совпадении; `AddTranslationString` возвращает результат `addTranslation` (`existed`) ([`RmlUi_SystemInterface.cpp#L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_SystemInterface.cpp#L57), [`TranslationTable.h#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/TranslationTable.h#L18)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: геометрия, координатные преобразования, `dp_ratio` и шрифтовые API сверены с исходниками на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`/`DOCUMENTED`: формула `ui_scale` взята из официальной статьи; `ui_scale` и `Language` отсутствуют в `inventory/engine-config.json` как встроенные переменные.
    - [`doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L60) — источник формулы масштабирования (`DOCUMENTED`).

## Связанные материалы

- [Обзор UI](index.md) · [RmlUi](rmlui.md) · [HUD](hud.md) · [Рисование виджетов](../widgets/drawing.md) · [Производительность](../widgets/performance.md)
- [Конфигурация движка](../configuration/engine-config.md) · [Команды](../configuration/commands.md)
- [Проект 15-game-hud](../projects/15-game-hud.md) · [Проект 16-custom-widget](../projects/16-custom-widget.md)

## Следующий шаг

Изучите [UI-библиотеки и готовые компоненты](ui-libraries.md) и [примеры UI](examples/README.md), чтобы выбрать подход для своего проекта.

<div class="lesson-nav" markdown>

[← RmlUi](rmlui.md){ .md-button }

[Далее: UI-библиотеки →](ui-libraries.md){ .md-button .md-button--primary .lesson-next }

</div>
