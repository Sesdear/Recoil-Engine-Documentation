# Сделать HUD-панель на RmlUi

**Статус:** `VERIFIED_SOURCE` для `RmlUi` bindings и порядка отрисовки; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`). Рабочий пример с ресурсами/выделением — [../user-interface/examples/rml-hud/README.md](../user-interface/examples/rml-hud/README.md).

## Задача

Добавить в LuaUI панель с данными игры (ресурсы, время, выделенный юнит), используя RML/RCSS вместо ручной отрисовки через `gl`.

## Контекст

- RmlUi доступен **только в `LuaUI`**; в `LuaMenu`/`LuaRules`/`LuaGaia` таблицы `RmlUi` нет ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)).
- RML-документ загружается из VFS (`SPRING_VFS_RAW_FIRST`), например `luaui/widgets/my_panel.rml` (файл лежит в `LuaUI/Widgets/my_panel.rml`).
- RmlUi перехватывает ввод над интерактивными элементами раньше LuaUI; RmlUi рендерится после LuaUI `DrawScreen` ([`Game.cpp#L1588`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1588)).

## Минимальный пример

### `LuaUI/Widgets/my_panel.lua`

```lua
-- LuaUI/Widgets/my_panel.lua
if not RmlUi then
    return
end

local widget = widget

function widget:GetInfo()
    return {
        name    = "My Rml Panel",
        desc    = "Панель ресурсов на RmlUi",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = -1000,
        enabled = true,
    }
end

local CONTEXT = "shared"
local MODEL = "my_panel_model"

local function GetContext()
    return RmlUi.GetContext(CONTEXT) or RmlUi.CreateContext(CONTEXT)
end

local function UpdateModel()
    local dm = widget.dm
    if not dm then
        return
    end
    local teamID = Spring.GetMyTeamID()
    local metal, metalMax = 0, 0
    local energy, energyMax = 0, 0
    if teamID then
        metal, metalMax = Spring.GetTeamResources(teamID, "metal")
        energy, energyMax = Spring.GetTeamResources(teamID, "energy")
    end
    local metalInt = math.floor(metal or 0)
    local energyInt = math.floor(energy or 0)
    if dm.metal ~= metalInt then dm.metal = metalInt end
    if dm.energy ~= energyInt then dm.energy = energyInt end
    if dm.title == nil then dm.title = "My Panel" end
end

function widget:Initialize()
    widget.ctx = GetContext()
    if not widget.ctx then
        Spring.Echo("[my_panel] no RmlUi context")
        return
    end

    widget.model = {
        title = "My Panel",
        metal = 0,
        energy = 0,
        visible = true,
    }
    -- Обязательно сохраните возвращаемый handle data model!
    widget.dm = widget.ctx:OpenDataModel(MODEL, widget.model)
    if not widget.dm then
        Spring.Echo("[my_panel] failed to open data model")
        return
    end

    -- Второй аргумент становится таблицей widget в inline-событиях (onclick="widget:...")
    widget.doc = widget.ctx:LoadDocument("luaui/widgets/my_panel.rml", widget)
    if not widget.doc then
        Spring.Echo("[my_panel] failed to load luaui/widgets/my_panel.rml")
        widget.ctx:RemoveDataModel(MODEL)
        widget.dm = nil
        return
    end
    widget.doc:Show()
    UpdateModel()
end

function widget:Update(dt)
    UpdateModel()
end

function widget:TogglePanel()
    if widget.dm then
        widget.dm.visible = not widget.dm.visible
    end
end

function widget:Shutdown()
    if widget.ctx then
        widget.ctx:RemoveDataModel(MODEL)
    end
    if widget.doc then
        widget.doc:Close()
    end
    widget.doc = nil
    widget.dm = nil
    widget.ctx = nil
end
```

### `LuaUI/Widgets/my_panel.rml`

```html
<rml>
<head>
    <title>My Panel</title>
    <link type="text/rcss" href="my_panel.rcss" />
</head>
<body>
    <div id="panel" data-model="my_panel_model">
        <div id="header">
            <span id="title">{{title}}</span>
            <button onclick="widget:TogglePanel()">Toggle</button>
        </div>
        <div id="body" data-if="visible">
            <div>Metal: {{metal}}</div>
            <div>Energy: {{energy}}</div>
        </div>
    </div>
</body>
</rml>
```

### `LuaUI/Widgets/my_panel.rcss`

```css
body {
    font-size: 14dp;
    color: white;
}
#panel {
    display: block;
    position: absolute;
    left: 12dp;
    top: 12dp;
    width: 220dp;
    padding: 8dp;
    background-color: rgba(10, 16, 24, 220);
    border: 1dp #35506e;
}
#header {
    display: block;
    margin-bottom: 6dp;
}
#body {
    display: block;
}
```

Файлы `my_panel.rml` и `my_panel.rcss` должны лежать в `LuaUI/Widgets/`; стиль подключается относительно RML-документа (`href="my_panel.rcss"` означает тот же каталог VFS).

## Пояснение

### Контекст и документ

```lua
local ctx = RmlUi.GetContext("shared") or RmlUi.CreateContext("shared")
local doc = ctx:LoadDocument("luaui/widgets/my_panel.rml", widget)
doc:Show()
```

- `RmlUi.CreateContext(name)` создаёт контекст, `GetContext(name)` возвращает существующий; контекст `"shared"` удобно переиспользовать между виджетами ([`Global.cpp#L142`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142)).
- `ctx:LoadDocument(path, widgetTable)` загружает RML из VFS; второй аргумент кладётся в окружение документа как `widget` и доступен в inline-обработчиках `onclick="widget:Method()"` ([`Context.cpp#L407`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L407)).
- `doc:Show()`/`doc:Hide()`/`doc:Close()`, `doc:ReloadStyleSheet()` — управление документом ([`Document.cpp#L143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Document.cpp#L143)).

### Data model

- `ctx:OpenDataModel(name, table)` возвращает handle `SolLuaDataModel<T>`; **handle нужно хранить** (в `widget.dm`), иначе движок может упасть при обращении к модели ([`Context.cpp#L457`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Context.cpp#L457)).
- Присваивание `dm.metal = value` помечает поле dirty и обновляет привязки; для вложенных таблиц используйте `local t = dm:__GetTable(); ...; dm:__SetDirty("key")`.
- В RML используйте `data-model="my_panel_model"` на корневом элементе модели, `{{field}}` для вывода значений, `data-if="visible"` для условного показа (не пытайтесь использовать JS-подобные выражения вроде `{{open ? '' : 'hidden'}}`: это не обязательно поддерживается и требует проверки).
- `data-for="item, i: items"` для списков, `data-class-name="field"`, `data-checked="field"` — привязки RmlUi (см. [../user-interface/rmlui.md](../user-interface/rmlui.md)).

### Стили

RmlUi не имеет браузерного default stylesheet: без явных правил элементы могут не отображаться. Задавайте `display`, `position`, размеры, цвета и рамки. Помните: alpha в `rgba()` — `0..255`, `opacity` — `0..1`, поддерживаются только сплошные рамки (`border: 1dp #color;`), списки `ul/ol/li` не имеют встроенных маркеров.

### Обновление и очистка

- Обновляйте модель в `Update(dt)`/`GameFrame`, а не в `DrawScreen`; проверяйте изменение значения перед присваиванием (`if dm.metal ~= value then dm.metal = value end`), чтобы не генерировать лишние `DirtyVariable`.
- В `Shutdown` вызывайте `ctx:RemoveDataModel(MODEL)` и `doc:Close()`, иначе при перезагрузке отдельного виджета останутся модель/документ.
- Если несколько виджетов используют контекст `"shared"`, имена data model должны быть уникальными; не закрывайте контекст, если им пользуются другие виджеты.

## Ограничения

- Только `LuaUI`; в других окружениях `RmlUi` нет.
- RML — well-formed XML; проверяйте закрытие тегов и кавычки.
- RmlUi обрабатывает ввод над интерактивными элементами раньше LuaUI; если виджет ещё и перехватывает `MousePress`, учитывайте это.
- Не создавайте новый контекст/документ в `DrawScreen` каждый кадр и не вызывайте `ReloadStyleSheet()` в горячем цикле.
- Сложные возможности RmlUi (формы, drag-and-drop, SVG) требуют отдельной проверки: пример выше покрывает только базовую панель и текстовые привязки; пример с ресурсами/выделением — [../user-interface/examples/rml-hud/widget.lua](../user-interface/examples/rml-hud/widget.lua).

## Связанные разделы

- [../user-interface/rmlui.md](../user-interface/rmlui.md) · [../user-interface/examples/rml-hud/README.md](../user-interface/examples/rml-hud/README.md) · [../user-interface/examples/gl-hud/README.md](../user-interface/examples/gl-hud/README.md)
- [../user-interface/hud.md](../user-interface/hud.md) · [../widgets/drawing.md](../widgets/drawing.md) · [custom-resource.md](custom-resource.md)
